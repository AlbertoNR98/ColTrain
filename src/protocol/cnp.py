# src/protocol/cnp.py
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Protocol

from src.agents.critic import CriticAgent
from src.music.models import Phrase, PhraseSpec
from src.protocol.acl import ACLMessage, Performative
from src.protocol.bus import MessageBus

# Define el tipo de función que se utiliza para elegir la propuesta ganadora
ProposalSelector = Callable[[list[ACLMessage], PhraseSpec], tuple[str, Phrase] | None]


class CNPParticipant(Protocol):
    """
    Define la interfaz que deben implementar los agentes que participan en el CNP.

    Attributes:
        agent_id: Identificador único del agente participante.
    """

    agent_id: str

    def process_cfp(self, bus: MessageBus, cfp_msg: ACLMessage) -> ACLMessage:
        """
        Procesa una convocatoria y responde con una oferta o un rechazo.
        """
        ...

    def process_decision(
        self, bus: MessageBus, decision_msg: ACLMessage
    ) -> ACLMessage | None:
        """
        Procesa la decisión del Director y entrega la frase si ha sido seleccionado.
        """
        ...


@dataclass(frozen=True)
class CNPRoundResult:
    """
    Almacena el resultado de una ronda de negociación entre los agentes.

    Attributes:
        conversation_id: Identificador único de la ronda de negociación.
        phrase_id: Índice de la frase negociada (0..5).
        winner_id: Identificador del agente seleccionado, o None si no hay ganador.
        delivered_phrase: Frase entregada por el ganador, o None si no se recibe correctamente.
        proposals: Mensajes PROPOSE enviados por los participantes.
        refusals: Mensajes REFUSE enviados por los participantes.
    """

    conversation_id: str
    phrase_id: int
    winner_id: str | None
    delivered_phrase: Phrase | None
    proposals: list[ACLMessage] = field(default_factory=list)
    refusals: list[ACLMessage] = field(default_factory=list)


def default_critic_selector(
    critic: CriticAgent,
    weights: dict[str, float] | None = None,
) -> ProposalSelector:
    """
    Crea una función que selecciona la mejor frase según la evaluación del agente crítico.

    Args:
        critic: Agente encargado de comprobar y puntuar las frases candidatas.
        weights: Peso de cada métrica ('harmony', 'coherence', 'variety', 'expressivity').
            Si no se indican, todas tienen la misma importancia.

    Returns:
        Función que recibe las propuestas y devuelve el identificador del ganador
        junto con la frase seleccionada, o None si no hay ninguna válida.
    """
    # Se utilizan pesos iguales cuando no se proporciona una configuración personalizada
    active_weights = weights or {
        "harmony": 0.25,
        "coherence": 0.25,
        "variety": 0.25,
        "expressivity": 0.25,
    }

    def _select(
        proposals: list[ACLMessage], spec: PhraseSpec
    ) -> tuple[str, Phrase] | None:
        best_choice: tuple[str, Phrase] | None = None
        best_score = -1.0

        for prop in proposals:
            candidates: list[Phrase] = prop.content.get("candidates", [])

            # Se comprueban todas las alternativas enviadas por cada participante
            for phrase in candidates:
                # Las frases que incumplen las restricciones musicales quedan descartadas
                is_valid, _ = critic.check_hard_constraints(phrase, spec)
                if not is_valid:
                    continue

                metrics = critic.evaluate(phrase, spec)

                # Se calcula una puntuación conjunta a partir de las métricas y sus pesos
                score = sum(active_weights.get(k, 0.0) * v for k, v in metrics.items())

                # Se conserva la frase con mayor puntuación encontrada hasta el momento
                if score > best_score:
                    best_score = score
                    best_choice = (prop.sender, phrase)

        return best_choice

    return _select


class ContractNetProtocol:
    """
    Coordina la selección de frases musicales mediante el Contract Net Protocol.

    El proceso de negociación consta de cuatro fases:
    1. El Director convoca a los solistas mediante mensajes CFP.
    2. Los solistas presentan sus propuestas o rechazan la convocatoria.
    3. El Director evalúa las propuestas y comunica su decisión.
    4. El agente seleccionado entrega la frase mediante un mensaje INFORM.

    Attributes:
        bus: Bus de mensajes compartido por los agentes.
        manager_id: Identificador del agente que dirige la negociación.
        critic: Agente encargado de evaluar las propuestas en la selección por defecto.
    """

    def __init__(
        self,
        bus: MessageBus,
        manager_id: str = "cnp_manager",
        critic: CriticAgent | None = None,
    ) -> None:
        """
        Configura el gestor de la negociación y lo registra en el bus de mensajes.

        Args:
            bus: Bus de mensajes compartido por todos los agentes.
            manager_id: Identificador del agente que inicia las convocatorias.
            critic: Agente utilizado para evaluar las propuestas. Si no se indica,
                se crea una instancia por defecto.
        """
        self.bus: MessageBus = bus
        self.manager_id: str = manager_id

        # Se crea un evaluador por defecto si no se proporciona uno
        self.critic: CriticAgent = critic or CriticAgent()
        self.bus.register(self.manager_id)

    def run_round(
        self,
        spec: PhraseSpec,
        participants: list[CNPParticipant],
        conversation_id: str | None = None,
        num_candidates: int = 2,
        epsilon: float = 0.0,
        weights: dict[str, float] | None = None,
        selector: ProposalSelector | None = None,
    ) -> CNPRoundResult:
        """
        Realiza una ronda completa para elegir una frase entre las propuestas recibidas.

        Args:
            spec: Especificación musical de la frase que se quiere generar.
            participants: Agentes que participan en la negociación.
            conversation_id: Identificador de la conversación. Si no se indica,
                se genera a partir del identificador de la frase.
            num_candidates: Número de alternativas que debe generar cada participante.
            epsilon: Probabilidad de exploración utilizada al generar las propuestas.
            weights: Pesos de las métricas utilizadas por el selector por defecto.
            selector: Función personalizada para elegir la propuesta ganadora. Si no se indica,
                se utiliza el selector basado en CriticAgent.

        Returns:
            Resultado de la ronda con el ganador, la frase entregada y las propuestas recibidas.
        """
        conv_id = conversation_id or f"cnp_phrase_{spec.phrase_id}"

        # Se registran los agentes para que puedan intercambiar mensajes durante la ronda
        for agent in participants:
            self.bus.register(agent.agent_id)

        # Fase 1: El Director envía la convocatoria a todos los participantes
        self.bus.broadcast(
            sender=self.manager_id,
            receivers=[p.agent_id for p in participants],
            performative=Performative.CFP,
            conversation_id=conv_id,
            content={
                "spec": spec,
                "num_candidates": num_candidates,
                "epsilon": epsilon,
                "weights": weights or {},
            },
        )

        # Fase 2: Cada participante recibe la convocatoria y prepara su respuesta
        for agent in participants:
            cfp_msgs = self.bus.receive(
                agent.agent_id,
                performative=Performative.CFP,
                conversation_id=conv_id,
            )
            for msg in cfp_msgs:
                agent.process_cfp(self.bus, msg)

        # El Director recoge las ofertas y los rechazos enviados por los participantes
        proposals = self.bus.receive(
            self.manager_id,
            performative=Performative.PROPOSE,
            conversation_id=conv_id,
        )
        refusals = self.bus.receive(
            self.manager_id,
            performative=Performative.REFUSE,
            conversation_id=conv_id,
        )

        # Si ningún agente presenta una oferta, no hay ninguna propuesta que evaluar
        if not proposals:
            return CNPRoundResult(
                conversation_id=conv_id,
                phrase_id=spec.phrase_id,
                winner_id=None,
                delivered_phrase=None,
                proposals=[],
                refusals=refusals,
            )

        # Fase 3: Se aplica el selector para decidir qué frase se adjudica
        active_selector = selector or default_critic_selector(
            self.critic, weights=weights
        )
        decision = active_selector(proposals, spec)

        # Si ninguna frase cumple los criterios de selección, se rechazan todas las ofertas
        if decision is None:
            for prop in proposals:
                self.bus.send(
                    ACLMessage(
                        performative=Performative.REJECT_PROPOSAL,
                        sender=self.manager_id,
                        receiver=prop.sender,
                        conversation_id=conv_id,
                        content={
                            "reason": "Ninguna propuesta alcanzó el criterio de selección."
                        },
                    )
                )

            # Los participantes reciben el rechazo y pueden liberar sus ofertas pendientes
            self._deliver_decisions(participants, conv_id)

            return CNPRoundResult(
                conversation_id=conv_id,
                phrase_id=spec.phrase_id,
                winner_id=None,
                delivered_phrase=None,
                proposals=proposals,
                refusals=refusals,
            )

        winner_id, selected_phrase = decision

        # El ganador recibe la frase seleccionada y los demás participantes reciben un rechazo
        for prop in proposals:
            if prop.sender == winner_id:
                self.bus.send(
                    ACLMessage(
                        performative=Performative.ACCEPT_PROPOSAL,
                        sender=self.manager_id,
                        receiver=prop.sender,
                        conversation_id=conv_id,
                        content={"selected_phrase": selected_phrase},
                    )
                )
            else:
                self.bus.send(
                    ACLMessage(
                        performative=Performative.REJECT_PROPOSAL,
                        sender=self.manager_id,
                        receiver=prop.sender,
                        conversation_id=conv_id,
                        content={"reason": f"Adjudicada a {winner_id}."},
                    )
                )

        # Fase 4: Los participantes procesan la decisión y el ganador entrega su frase
        self._deliver_decisions(participants, conv_id)

        informs = self.bus.receive(
            self.manager_id,
            performative=Performative.INFORM,
            conversation_id=conv_id,
        )

        # Se retiran los posibles mensajes de error para evitar que queden pendientes
        self.bus.receive(
            self.manager_id,
            performative=Performative.FAILURE,
            conversation_id=conv_id,
        )

        # Si no se recibe INFORM, la frase no se considera entregada
        delivered: Phrase | None = informs[0].content.get("phrase") if informs else None

        return CNPRoundResult(
            conversation_id=conv_id,
            phrase_id=spec.phrase_id,
            winner_id=winner_id if delivered is not None else None,
            delivered_phrase=delivered,
            proposals=proposals,
            refusals=refusals,
        )

    def _deliver_decisions(
        self, participants: list[CNPParticipant], conv_id: str
    ) -> None:
        """
        Hace llegar a cada participante la decisión correspondiente a su propuesta.

        Args:
            participants: Agentes que han participado en la ronda.
            conv_id: Identificador de la conversación cuyas decisiones se van a procesar.
        """
        for agent in participants:
            # Cada agente recoge los mensajes dirigidos a él dentro de esta conversación
            decisions = self.bus.receive(agent.agent_id, conversation_id=conv_id)
            for msg in decisions:
                agent.process_decision(self.bus, msg)
