# src/agents/director.py

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.agents.critic import CriticAgent
from src.music.environment import BluesEnvironment
from src.music.models import Phrase, PhraseSpec
from src.protocol.acl import ACLMessage
from src.protocol.bus import MessageBus
from src.protocol.cnp import CNPParticipant, ContractNetProtocol

# Pesos de las métricas musicales para cada frase del solo
DEFAULT_DRAMATIC_ARC: tuple[dict[str, float], ...] = (
    # Frase 1 (I7): apertura estable y melódica (favorece perfil Formal)
    {"harmony": 0.50, "coherence": 0.35, "variety": 0.10, "expressivity": 0.05},
    # Frase 2 (I7): asentamiento armónico
    {"harmony": 0.45, "coherence": 0.35, "variety": 0.10, "expressivity": 0.10},
    # Frase 3 (IV7): desarrollo e introducción de tensión blues
    {"harmony": 0.25, "coherence": 0.20, "variety": 0.20, "expressivity": 0.35},
    # Frase 4 (I7): crecimiento expresivo
    {"harmony": 0.15, "coherence": 0.15, "variety": 0.20, "expressivity": 0.50},
    # Frase 5 (V7-IV7): clímax del solo (favorece perfil Expresivo)
    {"harmony": 0.10, "coherence": 0.10, "variety": 0.20, "expressivity": 0.60},
    # Frase 6 (I7-V7): resolución y cierre limpio (vuelve a perfil Formal)
    {"harmony": 0.50, "coherence": 0.35, "variety": 0.10, "expressivity": 0.05},
)


@dataclass
class DirectorBeliefs:
    """
    Guarda la información que el Director utiliza durante la composición: creencias sobre
    el entorno musical y los solistas.

    Attributes:
        progression_name: Nombre de la progresión de blues utilizada.
        prev_pitch: Última nota MIDI para mantener la continuidad entre frases.
        history: Frases aceptadas durante el solo.
        reputation: Reputación actual de cada solista, entre 0.0 y 1.0.
        win_counts: Número de frases ganadas por cada agente.
        fraud_events: Registro de engaños e incumplimientos detectados.
        replan_count: Número de negociaciones que han tenido que repetirse.
        pareto_history: Frentes de Pareto calculados durante las negociaciones.
    """

    progression_name: str
    prev_pitch: int | None = None
    history: list[Phrase] = field(default_factory=list)
    reputation: dict[str, float] = field(default_factory=dict)
    win_counts: dict[str, int] = field(default_factory=dict)
    fraud_events: list[dict[str, Any]] = field(default_factory=list)
    replan_count: int = 0
    pareto_history: list[dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True)
class DirectorDesires:
    """
    Define las preferencias musicales y las condiciones de aceptación del Director.

    Attributes:
        dramatic_arc: Pesos de las métricas musicales para cada frase.
        min_quality_threshold: Calidad media mínima exigida a una frase.
        min_reputation_threshold: Reputación mínima para participar en una convocatoria.
        fraud_gap_threshold: Diferencia máxima permitida entre utilidad declarada y real.
        reputation_penalty: Penalización aplicada al detectar un engaño.
        reputation_reward: Aumento de reputación tras una entrega correcta.
    """

    dramatic_arc: tuple[dict[str, float], ...] = DEFAULT_DRAMATIC_ARC
    min_quality_threshold: float = 0.45
    min_reputation_threshold: float = 0.40
    fraud_gap_threshold: float = 0.25
    reputation_penalty: float = 0.40
    reputation_reward: float = 0.05


@dataclass(frozen=True)
class DirectorIntention:
    """
    Contiene las decisiones del Director para negociar una frase.

    Attributes:
        phrase_id: Identificador de la frase objetivo (0..5).
        target_weights: Pesos de las métricas que se tendrán en cuenta.
        eligible_ids: Identificadores de los solistas que pueden participar.
        attempt: Número de intento de la negociación.
    """

    phrase_id: int
    target_weights: dict[str, float]
    eligible_ids: tuple[str, ...]
    attempt: int = 1


class DirectorBDI:
    """
    Coordina a los solistas y dirige la composición mediante BDI y CNP.

    Comprueba las propuestas, selecciona las mejores y mantiene la reputación
    de los agentes. Si una entrega no cumple los requisitos, puede convocar
    una nueva negociación.

    Attributes:
        agent_id: Identificador del Director en el sistema de mensajería.
        bus: Bus utilizado para intercambiar mensajes ACL.
        critic: Evaluador encargado de comprobar y puntuar las frases.
        cnp: Gestor del protocolo Contract Net Protocol.
        desires: Preferencias musicales y umbrales de aceptación.
        use_pareto: Indica si se utiliza el Frente de Pareto.
        use_verification: Indica si se comprueban las ofertas y las entregas.
        beliefs: Información que el Director actualiza durante la composición.
    """

    def __init__(
        self,
        bus: MessageBus,
        critic: CriticAgent | None = None,
        agent_id: str = "director_bdi",
        desires: DirectorDesires | None = None,
        use_pareto: bool = True,
        use_verification: bool = True,
    ) -> None:
        """
        Inicializa el Director y lo registra como gestor en el ContractNetProtocol.

        Args:
            bus: Bus de mensajes compartido por los agentes.
            critic: Evaluador musical. Si no se proporciona, se crea uno.
            agent_id: Identificador del Director en los mensajes ACL.
            desires: Preferencias y umbrales utilizados para tomar decisiones.
            use_pareto: Activa la selección mediante el Frente de Pareto.
            use_verification: Activa la comprobación de entregas y reputación.
        """
        self.agent_id: str = agent_id
        self.bus: MessageBus = bus
        self.critic: CriticAgent = critic or CriticAgent()

        self.cnp: ContractNetProtocol = ContractNetProtocol(
            bus=bus, manager_id=agent_id, critic=self.critic
        )

        self.desires: DirectorDesires = desires or DirectorDesires()
        self.use_pareto: bool = use_pareto
        self.use_verification: bool = use_verification
        self.beliefs: DirectorBeliefs = DirectorBeliefs(progression_name="")

    def _init_beliefs(
        self, env: BluesEnvironment, participants: list[CNPParticipant]
    ) -> None:
        """
        Inicializa las creencias del Director al comenzar el solo.

        Args:
            env: Entorno musical utilizado durante la composición.
            participants: Solistas disponibles para participar.
        """
        # Todos los agentes empiezan con la misma reputación
        self.beliefs = DirectorBeliefs(
            progression_name=env.progression_name,
            reputation={p.agent_id: 1.0 for p in participants},
            win_counts={p.agent_id: 0 for p in participants},
        )

    def deliberate(
        self,
        phrase_id: int,
        participants: list[CNPParticipant],
        excluded_ids: set[str] | None = None,
        attempt: int = 1,
    ) -> DirectorIntention:
        """
        Genera la intención activa para una frase combinando creencias y deseos.

        Los solistas con reputación inferior al mínimo quedan excluidos.
        Si ninguno cumple el umbral, se selecciona al mejor valorado.

        Args:
            phrase_id: Identificador de la frase que se quiere componer.
            participants: Lista de solistas disponibles.
            excluded_ids: Agentes excluidos temporalmente de la negociación.
            attempt: Número de intento actual.

        Returns:
            Intención con los participantes y los pesos musicales seleccionados.
        """
        excluded = excluded_ids or set()

        # Se obtienen los pesos correspondientes a la frase actual
        arc = self.desires.dramatic_arc
        weights = arc[phrase_id % len(arc)]

        if self.use_verification:
            eligible = [
                p.agent_id
                for p in participants
                if p.agent_id not in excluded
                and self.beliefs.reputation.get(p.agent_id, 1.0)
                >= self.desires.min_reputation_threshold
            ]
        else:
            eligible = [p.agent_id for p in participants if p.agent_id not in excluded]

        # Si todos quedan excluidos, se recupera el agente con mayor reputación
        if not eligible:
            fallback = [p.agent_id for p in participants if p.agent_id not in excluded]
            if fallback:
                best_rep = max(
                    fallback, key=lambda aid: self.beliefs.reputation.get(aid, 0.0)
                )
                eligible = [best_rep]
            else:
                eligible = [participants[0].agent_id]

        return DirectorIntention(
            phrase_id=phrase_id,
            target_weights=weights,
            eligible_ids=tuple(eligible),
            attempt=attempt,
        )

    def _penalize_agent(
        self, agent_id: str, phrase_id: int, reason: str, details: dict[str, Any]
    ) -> None:
        """
        Reduce la reputación de un agente y registra el motivo en las creencias.

        Args:
            agent_id: Identificador del agente penalizado.
            phrase_id: Frase en la que se detectó el problema.
            reason: Motivo de la penalización.
            details: Información adicional sobre el incidente.
        """
        old_rep = self.beliefs.reputation.get(agent_id, 1.0)

        # La reputación nunca puede ser inferior a cero
        new_rep = max(0.0, round(old_rep - self.desires.reputation_penalty, 4))
        self.beliefs.reputation[agent_id] = new_rep

        # Se guarda el incidente para poder analizarlo posteriormente
        self.beliefs.fraud_events.append(
            {
                "phrase_id": phrase_id,
                "agent_id": agent_id,
                "reason": reason,
                "old_reputation": old_rep,
                "new_reputation": new_rep,
                **details,
            }
        )

    def _build_selector(self, intention: DirectorIntention):
        """
        Prepara la función que selecciona la mejor propuesta de cada negociación.

        Sin verificación, utiliza la utilidad declarada por los solistas.
        Con verificación, comprueba la calidad real de las frases con CriticAgent y
        tiene en cuenta el Frente de Pareto, los pesos musicales y la reputación de cada agente.

        Args:
            intention: Intención del Director con los pesos de la frase.

        Returns:
            Función que selecciona el agente ganador y su frase.
        """

        def _naive_selector(
            proposals: list[ACLMessage], spec: PhraseSpec
        ) -> tuple[str, Phrase] | None:
            best_choice: tuple[str, Phrase] | None = None
            best_claim = -1.0

            # Se elige la propuesta con mayor utilidad declarada
            for prop in proposals:
                claim = float(prop.content.get("claimed_utility", 0.0))
                candidates: list[Phrase] = prop.content.get("candidates", [])

                if candidates and claim > best_claim:
                    best_claim = claim
                    best_choice = (prop.sender, candidates[0])

            return best_choice

        def _verified_selector(
            proposals: list[ACLMessage], spec: PhraseSpec
        ) -> tuple[str, Phrase] | None:
            evaluated: list[tuple[str, Phrase, dict[str, float]]] = []

            for prop in proposals:
                claimed = float(prop.content.get("claimed_utility", 0.0))
                candidates: list[Phrase] = prop.content.get("candidates", [])
                sender_best_real = -1.0

                # Se comprueba cada candidata y se calcula su utilidad real
                for phrase in candidates:
                    is_valid, _ = self.critic.check_hard_constraints(phrase, spec)

                    if not is_valid:
                        continue

                    metrics = self.critic.evaluate(phrase, spec)
                    real_util = sum(metrics.values()) / len(metrics)
                    sender_best_real = max(sender_best_real, real_util)
                    evaluated.append((prop.sender, phrase, metrics))

                # Se detectan las ofertas que exageran demasiado su utilidad
                if (
                    sender_best_real >= 0.0
                    and (claimed - sender_best_real) > self.desires.fraud_gap_threshold
                ):
                    self._penalize_agent(
                        agent_id=prop.sender,
                        phrase_id=spec.phrase_id,
                        reason="inflated_claim_in_propose",
                        details={
                            "claimed_utility": round(claimed, 4),
                            "real_utility": round(sender_best_real, 4),
                        },
                    )

            # Si ninguna candidata cumple las restricciones, no hay ganador
            if not evaluated:
                return None

            # Se eliminan las propuestas dominadas si está activada la selección por Pareto
            pool = self.critic.pareto_front(evaluated) if self.use_pareto else evaluated

            # Se guarda el resultado para analizar las propuestas de cada ronda
            self.beliefs.pareto_history.append(
                {
                    "phrase_id": spec.phrase_id,
                    "attempt": intention.attempt,
                    "all_candidates": [
                        {"sender": s, "metrics": m} for s, _, m in evaluated
                    ],
                    "pareto_front": [{"sender": s, "metrics": m} for s, _, m in pool],
                }
            )

            best_choice: tuple[str, Phrase] | None = None
            best_score = -1.0

            # Se combinan los pesos musicales con la reputación de cada agente
            for sender_id, phrase, metrics in pool:
                rep = self.beliefs.reputation.get(sender_id, 1.0)

                weighted = sum(
                    intention.target_weights.get(k, 0.0) * v for k, v in metrics.items()
                )

                # Una reputación baja reduce la puntuación final de la propuesta
                score = weighted * (0.3 + 0.7 * rep)

                if score > best_score:
                    best_score = score
                    best_choice = (sender_id, phrase)

            return best_choice

        # Se utiliza el selector correspondiente al modo de verificación
        return _verified_selector if self.use_verification else _naive_selector

    def compose_solo(
        self,
        env: BluesEnvironment,
        participants: list[CNPParticipant],
        num_candidates: int = 2,
        max_replans: int = 2,
    ) -> list[Phrase]:
        """
        Coordina la composición del solo mediante el ciclo BDI y el protocolo CNP.

        Para cada frase, selecciona a los participantes, evalúa sus propuestas
        y comprueba la entrega del ganador. Si detecta algún problema, puede
        excluir al agente responsable y repetir la negociación.

        Args:
            env: Entorno musical utilizado durante la composición.
            participants: Solistas disponibles para generar las frases.
            num_candidates: Número de propuestas solicitadas a cada solista.
            max_replans: Número máximo de reintentos por frase.

        Returns:
            Lista ordenada de frases aceptadas que forman el solo.

        Raises:
            RuntimeError: Si no se consigue una frase después de agotar los intentos.
        """
        self._init_beliefs(env, participants)

        # Permite recuperar cada solista a partir de su identificador
        by_id = {p.agent_id: p for p in participants}

        for phrase_id in range(env.num_phrases):
            spec = env.get_phrase_spec(
                phrase_id=phrase_id,
                prev_pitch=self.beliefs.prev_pitch,
            )

            excluded_ids: set[str] = set()
            accepted_phrase: Phrase | None = None
            winner_id: str | None = None

            # Se realiza una convocatoria inicial y, si hace falta, varias replanificaciones
            for attempt in range(1, max_replans + 2):
                intention = self.deliberate(
                    phrase_id=phrase_id,
                    participants=participants,
                    excluded_ids=excluded_ids,
                    attempt=attempt,
                )

                invited = [by_id[aid] for aid in intention.eligible_ids]

                # Cada convocatoria tiene un identificador propio
                conv_id = (
                    f"bdi_phrase_{phrase_id}"
                    if attempt == 1
                    else f"bdi_phrase_{phrase_id}_replan_{attempt - 1}"
                )

                result = self.cnp.run_round(
                    spec=spec,
                    participants=invited,
                    conversation_id=conv_id,
                    num_candidates=num_candidates,
                    weights=intention.target_weights,
                    selector=self._build_selector(intention),
                )

                # Se repite la convocatoria si no se recibe ninguna frase
                if result.delivered_phrase is None or result.winner_id is None:
                    if attempt <= max_replans:
                        self.beliefs.replan_count += 1
                    continue

                delivered = result.delivered_phrase
                cand_winner = result.winner_id

                # Se comprueba que la frase entregada cumple las condiciones establecidas
                if self.use_verification:
                    is_valid, _ = self.critic.check_hard_constraints(delivered, spec)
                    metrics = self.critic.evaluate(delivered, spec)
                    real_util = sum(metrics.values()) / len(metrics)
                    fraud_gap = delivered.claimed_utility - real_util

                    needs_replan = (
                        not is_valid
                        or real_util < self.desires.min_quality_threshold
                        or fraud_gap > self.desires.fraud_gap_threshold
                    )

                    if needs_replan and attempt <= max_replans:
                        self._penalize_agent(
                            agent_id=cand_winner,
                            phrase_id=phrase_id,
                            reason="post_delivery_verification_failed",
                            details={
                                "valid": is_valid,
                                "claimed_utility": round(delivered.claimed_utility, 4),
                                "real_utility": round(real_util, 4),
                            },
                        )

                        # Se excluye al agente para evitar que vuelva a ganar esta frase
                        excluded_ids.add(cand_winner)
                        self.beliefs.replan_count += 1
                        continue

                    # Se recompensa al agente cuando la entrega cumple las condiciones
                    old_rep = self.beliefs.reputation.get(cand_winner, 1.0)
                    self.beliefs.reputation[cand_winner] = min(
                        1.0,
                        round(old_rep + self.desires.reputation_reward, 4),
                    )

                accepted_phrase = delivered
                winner_id = cand_winner
                break

            # Si se agotan los intentos sin conseguir una frase, se detiene la composición
            if accepted_phrase is None or winner_id is None:
                raise RuntimeError(
                    f"El DirectorBDI no pudo obtener frase válida en frase {phrase_id}."
                )

            # Se actualizan las creencias con la frase y el agente ganador
            self.beliefs.history.append(accepted_phrase)
            self.beliefs.win_counts[winner_id] = (
                self.beliefs.win_counts.get(winner_id, 0) + 1
            )

            # La última nota se utiliza como referencia para la frase siguiente
            if accepted_phrase.sounded_events:
                self.beliefs.prev_pitch = accepted_phrase.sounded_events[-1].pitch

        return list(self.beliefs.history)
