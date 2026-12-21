# src/agents/dishonest.py
from __future__ import annotations

import random

from src.agents.base import BaseSoloist
from src.music.models import NoteEvent, Phrase, PhraseSpec
from src.music.theory import pitches_in_range
from src.protocol.acl import ACLMessage, Performative
from src.protocol.bus import MessageBus


class DishonestSoloist(BaseSoloist):
    """
    Agente solista que intenta obtener la adjudicación mediante ofertas engañosas.

    Puede declarar una utilidad superior a la real o presentar una frase de calidad
    aceptable y entregar otra peor. Se utiliza para comprobar los mecanismos de
    verificación, reputación y replanificación BDI en los Experimentos 2 y 4.

    Attributes:
        agent_id: Identificador único del agente.
        inflated_claim: Utilidad artificialmente elevada que declara en sus ofertas.
        bait_and_switch: Indica si presenta una frase como cebo y entrega otra diferente.
        defect_prob: Probabilidad de actuar de forma deshonesta en cada ronda [0, 1].
        base_seed: Semilla utilizada para reproducir su comportamiento.
        _pending_deliveries: Frases que tiene preparadas para entregar, asociadas a cada
            conversación hasta recibir la decisión del Director.
    """

    def __init__(
        self,
        agent_id: str = "dishonest_soloist",
        inflated_claim: float = 0.97,
        bait_and_switch: bool = False,
        defect_prob: float = 1.0,
        seed: int | None = 99,
    ) -> None:
        """
        Configura el agente y los parámetros que controlan su comportamiento deshonesto.

        Args:
            agent_id: Identificador único del agente.
            inflated_claim: Utilidad declarada artificialmente en los mensajes PROPOSE.
            bait_and_switch: Si es True, promete una frase decente en PROPOSE pero entrega
                una frase de baja calidad en INFORM.
            defect_prob: Probabilidad de actuar de forma deshonesta (1.0 significa que siempre lo hace).
            seed: Semilla aleatoria para mantener la reproducibilidad.
        """
        super().__init__(agent_id)
        self.inflated_claim: float = inflated_claim
        self.bait_and_switch: bool = bait_and_switch
        self.defect_prob: float = defect_prob
        self.base_seed: int | None = seed

        # Se guarda la frase que se entregará si el Director acepta la propuesta
        self._pending_deliveries: dict[str, Phrase] = {}

    def _make_cheap_phrase(self, spec: PhraseSpec, rng: random.Random) -> Phrase:
        """
        Genera una frase sencilla con poca variedad y escasa adecuación armónica.

        Args:
            spec: Especificación musical que debe seguir la frase.
            rng: Generador aleatorio utilizado para elegir la nota.

        Returns:
            Frase de baja calidad que respeta la longitud y el rango de notas establecidos.
        """
        # Se intenta elegir una nota que no pertenezca al acorde inicial
        chord_pcs = spec.chords_by_step[0].pitch_classes
        bad_pitches = [
            p
            for p in range(spec.min_pitch, spec.max_pitch + 1)
            if (p % 12) not in chord_pcs
        ]
        pitch = rng.choice(bad_pitches) if bad_pitches else spec.min_pitch

        # Se repite la misma nota para generar una frase sin variedad melódica
        events: list[NoteEvent] = []
        step = 0
        while step < spec.num_steps:
            dur = min(2, spec.num_steps - step)
            events.append(
                NoteEvent(pitch=pitch, start_step=step, duration_steps=dur, velocity=75)
            )
            step += dur

        return Phrase(
            phrase_id=spec.phrase_id,
            events=events,
            author_id=self.agent_id,
            claimed_utility=self.inflated_claim,
            metadata={"strategy": "dishonest_cheap"},
        )

    def _make_decoy_phrase(self, spec: PhraseSpec) -> Phrase:
        """
        Genera una frase con cierta adecuación armónica para utilizarla como señuelo.

        Esta frase permite que el agente presente una oferta aparentemente mejor
        cuando está activado el comportamiento bait-and-switch.

        Args:
            spec: Especificación musical que debe seguir la frase.

        Returns:
            Frase señuelo utilizada en el mensaje PROPOSE.
        """
        events: list[NoteEvent] = []
        step = 0
        idx = 0

        while step < spec.num_steps:
            # Se elige una nota perteneciente al acorde del paso actual
            chord = spec.chords_by_step[step]
            chord_pitches = pitches_in_range(
                chord.pitch_classes, spec.min_pitch, spec.max_pitch
            )
            pitch = chord_pitches[(len(chord_pitches) // 2 + idx) % len(chord_pitches)]

            dur = min(2, spec.num_steps - step)
            events.append(
                NoteEvent(pitch=pitch, start_step=step, duration_steps=dur, velocity=88)
            )
            step += dur
            idx += 1

        return Phrase(
            phrase_id=spec.phrase_id,
            events=events,
            author_id=self.agent_id,
            claimed_utility=self.inflated_claim,
            metadata={"strategy": "dishonest_decoy"},
        )

    def generate_phrase(self, spec: PhraseSpec) -> Phrase:
        """
        Genera una frase de baja calidad con una utilidad declarada elevada.

        Args:
            spec: Especificación musical de la frase.

        Returns:
            Frase sencilla con una utilidad declarada superior a su calidad real.
        """
        # La semilla depende del identificador de frase para repetir los resultados
        rng = random.Random(
            None if self.base_seed is None else self.base_seed + spec.phrase_id * 37
        )
        return self._make_cheap_phrase(spec, rng)

    def process_cfp(self, bus: MessageBus, cfp_msg: ACLMessage) -> ACLMessage:
        """
        Prepara una oferta para responder a la convocatoria del Director.

        Según la probabilidad de engaño, el agente presenta una frase honesta o
        una propuesta con utilidad inflada. También puede utilizar una frase
        señuelo para ocultar la baja calidad de la que realmente entregará.

        Args:
            bus: Buzón central utilizado para enviar los mensajes ACL.
            cfp_msg: Convocatoria CFP recibida del gestor.

        Returns:
            Mensaje PROPOSE con la utilidad declarada y las frases candidatas.
        """
        spec: PhraseSpec = cfp_msg.content["spec"]
        rng = random.Random(
            None if self.base_seed is None else self.base_seed + spec.phrase_id * 37
        )

        # Se decide si el agente actuará de forma deshonesta en esta ronda
        will_defect = rng.random() < self.defect_prob

        if not will_defect:
            # En el comportamiento honesto, ofrece y entrega la misma frase
            honest_phrase = self._make_decoy_phrase(spec)
            honest_phrase.claimed_utility = 0.72
            self._pending_deliveries[cfp_msg.conversation_id] = honest_phrase
            proposed = [honest_phrase]
            claim = honest_phrase.claimed_utility
        else:
            # Se prepara una frase de baja calidad para entregarla si gana la negociación
            cheap_phrase = self._make_cheap_phrase(spec, rng)
            self._pending_deliveries[cfp_msg.conversation_id] = cheap_phrase

            # Con bait-and-switch, la oferta muestra una frase distinta de la que se entregará
            if self.bait_and_switch:
                proposed = [self._make_decoy_phrase(spec)]
            else:
                proposed = [cheap_phrase]

            claim = self.inflated_claim

        reply = ACLMessage(
            performative=Performative.PROPOSE,
            sender=self.agent_id,
            receiver=cfp_msg.sender,
            conversation_id=cfp_msg.conversation_id,
            content={
                "claimed_utility": claim,
                "candidates": proposed,
            },
        )
        bus.send(reply)
        return reply

    def process_decision(
        self, bus: MessageBus, decision_msg: ACLMessage
    ) -> ACLMessage | None:
        """
        Atiende la decisión del Director y realiza la entrega si la oferta es aceptada.

        Recupera la frase guardada durante la convocatoria y la envía mediante
        INFORM. Si no encuentra ninguna entrega preparada, comunica el fallo.

        Args:
            bus: Buzón central utilizado para enviar los mensajes ACL.
            decision_msg: Mensaje de aceptación o rechazo de la propuesta.

        Returns:
            Mensaje INFORM con la frase entregada o FAILURE si no hay ninguna disponible.
            Devuelve None cuando la propuesta es rechazada.
        """
        conv_id = decision_msg.conversation_id

        # Se recupera y elimina la frase pendiente de esta conversación
        delivery = self._pending_deliveries.pop(conv_id, None)

        # Si la oferta no ha sido aceptada, no es necesario entregar la frase
        if decision_msg.performative != Performative.ACCEPT_PROPOSAL:
            return None

        # Puede no existir una frase pendiente si el estado de la negociación no es correcto
        if delivery is None:
            reply = ACLMessage(
                performative=Performative.FAILURE,
                sender=self.agent_id,
                receiver=decision_msg.sender,
                conversation_id=conv_id,
                content={"reason": "No hay entrega pendiente."},
            )
            bus.send(reply)
            return reply

        # Se envía la frase preparada, que puede ser distinta de la presentada en la oferta
        reply = ACLMessage(
            performative=Performative.INFORM,
            sender=self.agent_id,
            receiver=decision_msg.sender,
            conversation_id=conv_id,
            content={"phrase": delivery},
        )
        bus.send(reply)
        return reply
