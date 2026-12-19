# src/agents/soloist.py
from __future__ import annotations

from typing import Literal

from src.agents.base import BaseSoloist
from src.agents.critic import CriticAgent
from src.agents.profiles import RewardProfile
from src.music.models import NoteEvent, Phrase, PhraseSpec
from src.music.theory import pitches_in_range
from src.planning.mdp import PhraseMDP
from src.planning.qlearning import QLearningPlanner
from src.protocol.acl import ACLMessage, Performative
from src.protocol.bus import MessageBus


class ReactiveLayer:
    """
    Capa reactiva de prioridad máxima que garantiza restricciones duras.

    Corrige cualquier evento fuera de rango MIDI, desalineación temporal, duración
    incorrecta o exceso de silencios antes de emitir la frase.

    Attributes:
        min_sounded_notes: Número mínimo de notas sonoras garantizadas por frase.
    """

    def __init__(self, min_sounded_notes: int = 2) -> None:
        """
        Inicializa la capa reactiva de seguridad.

        Args:
            min_sounded_notes: Mínimo de notas no silenciosas exigidas.
        """
        self.min_sounded_notes: int = min_sounded_notes

    def repair(self, phrase: Phrase, spec: PhraseSpec) -> Phrase:
        """
        Verifica y repara una frase para asegurar el cumplimiento de restricciones duras.

        Args:
            phrase: Frase candidata generada por la capa deliberativa.
            spec: Especificación de la frase objetivo.

        Returns:
            Frase garantizada como válida en rango MIDI, duración y densidad sonora.
        """
        repaired: list[NoteEvent] = []
        current_step = 0

        for ev in phrase.events:
            if current_step >= spec.num_steps:
                break

            # Se limita la duración de cada evento para evitar que la frase exceda su horizonte
            dur = max(1, min(ev.duration_steps, spec.num_steps - current_step))
            pitch = ev.pitch

            # Las notas fuera del registro permitido se ajustan al límite más cercano
            if pitch is not None:
                pitch = max(spec.min_pitch, min(spec.max_pitch, pitch))

            repaired.append(
                NoteEvent(
                    pitch=pitch,
                    start_step=current_step,
                    duration_steps=dur,
                    velocity=ev.velocity,
                    articulation=ev.articulation,
                )
            )
            current_step += dur

        # Si la frase queda incompleta, se utiliza una nota del acorde vigente para completar los pasos restantes
        if current_step < spec.num_steps:
            remaining = spec.num_steps - current_step
            chord = spec.chords_by_step[current_step]
            fallback_pitches = pitches_in_range(
                chord.pitch_classes, spec.min_pitch, spec.max_pitch
            )
            fallback_pitch = (
                fallback_pitches[len(fallback_pitches) // 2]
                if fallback_pitches
                else spec.min_pitch
            )
            repaired.append(
                NoteEvent(
                    pitch=fallback_pitch,
                    start_step=current_step,
                    duration_steps=remaining,
                    velocity=85,
                )
            )

        # Se sustituyen silencios por notas armónicamente válidas si no se alcanza la densidad sonora mínima
        sounded_count = sum(1 for e in repaired if not e.is_rest)
        if sounded_count < self.min_sounded_notes:
            for idx, ev in enumerate(repaired):
                if ev.is_rest and sounded_count < self.min_sounded_notes:
                    chord = spec.chords_by_step[ev.start_step]
                    chord_pitches = pitches_in_range(
                        chord.pitch_classes, spec.min_pitch, spec.max_pitch
                    )
                    pitch = (
                        chord_pitches[len(chord_pitches) // 2]
                        if chord_pitches
                        else spec.min_pitch
                    )
                    repaired[idx] = NoteEvent(
                        pitch=pitch,
                        start_step=ev.start_step,
                        duration_steps=ev.duration_steps,
                        velocity=85,
                    )
                    sounded_count += 1

        # Se conserva la información original de la frase y se reemplaza únicamente su contenido musical
        return Phrase(
            phrase_id=phrase.phrase_id,
            events=repaired,
            author_id=phrase.author_id,
            claimed_utility=phrase.claimed_utility,
            metadata=dict(phrase.metadata),
        )


class DeliberativeLayer:
    """
    Capa deliberativa que planifica la frase mediante Value Iteration o Q-Learning.

    Attributes:
        planner_type: Tipo de planificador ('vi' o 'qlearning').
        planner: Instancia de PhraseMDP o QLearningPlanner.
    """

    def __init__(
        self,
        profile: RewardProfile,
        planner_type: Literal["vi", "qlearning"] = "vi",
        gamma: float = 0.95,
        ql_episodes: int = 1500,
    ) -> None:
        """
        Inicializa la capa deliberativa con el planificador elegido.

        Args:
            profile: Perfil musical (recompensas y escala preferida).
            planner_type: 'vi' para Value Iteration, 'qlearning' para Q-Learning (RL).
            gamma: Factor de descuento temporal.
            ql_episodes: Número de episodios si planner_type == 'qlearning'.

        Raises:
            ValueError: Si planner_type no es 'vi' ni 'qlearning'.
        """
        self.planner_type: str = planner_type

        # Se selecciona el algoritmo de planificación manteniendo una interfaz común para ambos métodos
        if planner_type == "vi":
            self.planner: PhraseMDP | QLearningPlanner = PhraseMDP(
                profile=profile, gamma=gamma
            )
        elif planner_type == "qlearning":
            self.planner = QLearningPlanner(
                profile=profile, gamma=gamma, episodes=ql_episodes
            )
        else:
            raise ValueError(f"planner_type desconocido: {planner_type}")

    def plan(
        self,
        spec: PhraseSpec,
        author_id: str,
        num_candidates: int = 1,
        epsilon: float = 0.0,
        seed: int | None = None,
    ) -> list[Phrase]:
        """
        Calcula una o varias frases candidatas para la especificación recibida.

        Args:
            spec: Especificación de la frase objetivo.
            author_id: Identificador del agente solista.
            num_candidates: Número de propuestas candidatas a generar.
            epsilon: Probabilidad de exploración en la extracción de la política.
            seed: Semilla aleatoria para reproducibilidad.

        Returns:
            Lista de objetos Phrase generados por el planificador.
        """
        return self.planner.generate_candidates(
            spec=spec,
            author_id=author_id,
            num_candidates=num_candidates,
            epsilon=epsilon,
            seed=seed,
        )


class SocialLayer:
    """
    Capa social responsable de decidir participación y formatear ofertas en el CNP.

    Attributes:
        supported_modes: Conjunto de modos musicales en los que el agente acepta pujar.
    """

    def __init__(self, supported_modes: frozenset[str] | None = None) -> None:
        """
        Inicializa la capa social del solista.

        Args:
            supported_modes: Modos musicales soportados ('major_blues', 'minor_blues').
                Si es None, acepta ambos modos.
        """
        self.supported_modes: frozenset[str] = supported_modes or frozenset(
            {"major_blues", "minor_blues"}
        )

    def should_bid(self, spec: PhraseSpec) -> bool:
        """
        Decide si el agente es capaz de responder a una convocatoria CFP.

        Args:
            spec: Especificación de la frase anunciada por el Director.

        Returns:
            True si el modo de la progresión está soportado; False para emitir REFUSE.
        """
        # El agente solo participa en convocatorias compatibles con sus modos musicales
        return spec.mode in self.supported_modes

    def prepare_offer(self, candidates: list[Phrase]) -> dict:
        """
        Empaqueta las frases candidatas en el contenido de un mensaje PROPOSE.

        Args:
            candidates: Lista de frases candidatas ordenadas por preferencia interna.

        Returns:
            Diccionario listo para enviarse como contenido del protocolo CNP.
        """
        # La oferta comunica la utilidad de la mejor propuesta y mantiene disponibles todas las alternativas
        best_claim = candidates[0].claimed_utility if candidates else 0.0
        return {
            "claimed_utility": best_claim,
            "candidates": candidates,
        }


class HybridSoloist(BaseSoloist):
    """
    Agente solista con arquitectura híbrida en 3 capas (Reactiva, Deliberativa, Social).

    Attributes:
        agent_id: Identificador único del agente.
        profile: Perfil musical que define su personalidad.
        reactive: Capa reactiva de seguridad.
        deliberative: Capa deliberativa (MDP Value Iteration o Q-Learning).
        social: Capa social para negociación en el protocolo CNP.
        base_seed: Semilla base para garantizar reproducibilidad frase a frase.
        _pending_offers: Frases propuestas que todavía están pendientes de resolución,
            organizadas por identificador de conversación.
        _self_critic: Autocrítica de la frase a generar, necesario para modo BDI.
    """

    def __init__(
        self,
        agent_id: str,
        profile: RewardProfile,
        planner_type: Literal["vi", "qlearning"] = "vi",
        gamma: float = 0.95,
        seed: int | None = 42,
        ql_episodes: int = 1500,
        supported_modes: frozenset[str] | None = None,
    ) -> None:
        """
        Inicializa el solista híbrido componiendo sus tres capas.

        Args:
            agent_id: Identificador único del solista.
            profile: Instancia de RewardProfile (ej. FormalProfile o ExpressiveProfile).
            planner_type: Algoritmo de la capa deliberativa ('vi' o 'qlearning').
            gamma: Factor de descuento temporal.
            seed: Semilla aleatoria base para reproducibilidad.
            ql_episodes: Episodios de entrenamiento si se usa 'qlearning'.
            supported_modes: Modos musicales soportados por la capa social.
        """
        super().__init__(agent_id)
        self.profile: RewardProfile = profile

        # Cada capa asume una responsabilidad independiente dentro del agente
        self.reactive: ReactiveLayer = ReactiveLayer()
        self.deliberative: DeliberativeLayer = DeliberativeLayer(
            profile=profile,
            planner_type=planner_type,
            gamma=gamma,
            ql_episodes=ql_episodes,
        )
        self.social: SocialLayer = SocialLayer(supported_modes=supported_modes)
        self.base_seed: int | None = seed
        self._pending_offers: dict[str, list[Phrase]] = {}
        self._self_critic: CriticAgent = CriticAgent()

    def generate_candidates(
        self,
        spec: PhraseSpec,
        num_candidates: int = 1,
        epsilon: float = 0.0,
    ) -> list[Phrase]:
        """
        Genera, repara y autoevalúa una o varias frases candidatas combinando
        las capas deliberativa y reactiva.

        Args:
            spec: Especificación de la frase objetivo.
            num_candidates: Número de propuestas candidatas a producir.
            epsilon: Exploración epsilon-greedy al extraer trayectorias.

        Returns:
            Lista de frases reparadas por la capa reactiva y listas para evaluarse.
        """
        # Se utiliza una semilla distinta para cada frase, manteniendo la reproducibilidad
        phrase_seed = (
            None if self.base_seed is None else self.base_seed + spec.phrase_id * 101
        )

        phrase_seed = (
            None if self.base_seed is None else self.base_seed + spec.phrase_id * 101
        )
        raw_candidates = self.deliberative.plan(
            spec=spec,
            author_id=self.agent_id,
            num_candidates=num_candidates,
            epsilon=epsilon,
            seed=phrase_seed,
        )

        repaired = [self.reactive.repair(p, spec) for p in raw_candidates]

        # Todas las frases son reparadas y autoevaluadas antes de ser devueltas
        for phrase in repaired:
            metrics = self._self_critic.evaluate(phrase, spec)
            phrase.claimed_utility = round(sum(metrics.values()) / len(metrics), 4)
        return repaired

    def generate_phrase(self, spec: PhraseSpec) -> Phrase:
        """
        Genera la mejor frase individual del solista para la especificación
        dada, sin exploración.

        Args:
            spec: Especificación de la frase a componer.

        Returns:
            Mejor objeto Phrase validado por la capa reactiva.
        """
        return self.generate_candidates(spec=spec, num_candidates=1, epsilon=0.0)[0]

    def process_cfp(self, bus: MessageBus, cfp_msg: ACLMessage) -> ACLMessage:
        """
        Procesa una convocatoria CFP recibida por el bus y responde PROPOSE o REFUSE.

        Args:
            bus: Buzón central de mensajería ACL.
            cfp_msg: Mensaje ACL con performativo CFP y la clave 'spec' en su contenido.

        Returns:
            Mensaje ACL enviado como respuesta (PROPOSE o REFUSE).
        """
        spec: PhraseSpec = cfp_msg.content["spec"]
        num_candidates: int = int(cfp_msg.content.get("num_candidates", 1))
        epsilon: float = float(cfp_msg.content.get("epsilon", 0.0))

        # El agente solo participa si admite el modo musical solicitado
        if not self.social.should_bid(spec):
            reply = ACLMessage(
                performative=Performative.REFUSE,
                sender=self.agent_id,
                receiver=cfp_msg.sender,
                conversation_id=cfp_msg.conversation_id,
                content={
                    "reason": f"Modo '{spec.mode}' no soportado por {self.agent_id}."
                },
            )
            bus.send(reply)
            return reply

        candidates = self.generate_candidates(
            spec=spec,
            num_candidates=num_candidates,
            epsilon=epsilon,
        )

        # Se guardan las alternativas para poder recuperar la elegida cuando llegue la decisión
        self._pending_offers[cfp_msg.conversation_id] = candidates
        offer_content = self.social.prepare_offer(candidates)

        reply = ACLMessage(
            performative=Performative.PROPOSE,
            sender=self.agent_id,
            receiver=cfp_msg.sender,
            conversation_id=cfp_msg.conversation_id,
            content=offer_content,
        )
        bus.send(reply)
        return reply

    def process_decision(
        self, bus: MessageBus, decision_msg: ACLMessage
    ) -> ACLMessage | None:
        """
        Procesa la resolución del Director (ACCEPT_PROPOSAL o REJECT_PROPOSAL).

        Si la propuesta es aceptada, entrega la frase adjudicada mediante un mensaje
        INFORM (o FAILURE si no dispone de la oferta). Si es rechazada, libera la oferta.

        Args:
            bus: Buzón central de mensajería ACL.
            decision_msg: Mensaje ACL de aceptación o rechazo.

        Returns:
            Mensaje INFORM/FAILURE enviado si fue aceptada, o None si fue rechazada.
        """
        conv_id = decision_msg.conversation_id

        # Se recuperan y eliminan las alternativas guardadas para esta conversación
        pending = self._pending_offers.pop(conv_id, [])

        if decision_msg.performative == Performative.REJECT_PROPOSAL:
            return None

        if decision_msg.performative != Performative.ACCEPT_PROPOSAL:
            return None

        # Se prioriza la frase elegida por el Director y se usa la primera oferta como alternativa
        chosen: Phrase | None = decision_msg.content.get("selected_phrase")
        if chosen is None and pending:
            chosen = pending[0]

        if chosen is None:
            reply = ACLMessage(
                performative=Performative.FAILURE,
                sender=self.agent_id,
                receiver=decision_msg.sender,
                conversation_id=conv_id,
                content={
                    "reason": "No se encontró ninguna frase pendiente para entregar."
                },
            )
            bus.send(reply)
            return reply

        reply = ACLMessage(
            performative=Performative.INFORM,
            sender=self.agent_id,
            receiver=decision_msg.sender,
            conversation_id=conv_id,
            content={"phrase": chosen},
        )
        bus.send(reply)
        return reply
