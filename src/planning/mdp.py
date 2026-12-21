# src/planning/mdp.py
from __future__ import annotations

import math
import random

from src.agents.profiles import Action, MDPState, RewardProfile
from src.music.models import NoteEvent, Phrase, PhraseSpec

# Estado completo del MDP: (paso_en_frase, ultima_nota, esta_sonando)
FullState = tuple[int, int | None, bool]


def transition(state: FullState, action: Action, num_steps: int) -> FullState:
    """
    Función de transición determinista s' = P(s, a) del MDP de una frase.

    Args:
        state: Estado actual (step, last_pitch, is_sounding).
        action: Acción aplicada (nota MIDI, 'HOLD' o None).
        num_steps: Número total de pasos de la frase (estado terminal al alcanzarlo).

    Returns:
        Siguiente estado FullState. Si se alcanza num_steps, devuelve el estado terminal.
    """
    step, last_pitch, is_sounding = state
    next_step = step + 1

    # Todas las acciones conducen al mismo estado terminal al finalizar la frase
    if next_step >= num_steps:
        return (num_steps, None, False)

    if action == "HOLD":
        return (next_step, last_pitch, is_sounding)
    if action is None:
        return (next_step, last_pitch, False)

    return (next_step, action, True)


def actions_to_events(
    actions: list[Action],
    spec: PhraseSpec,
    profile: RewardProfile,
) -> list[NoteEvent]:
    """
    Convierte una secuencia paso a paso de acciones MDP en eventos NoteEvent.

    Agrupa acciones 'HOLD' consecutivas en la duración de la nota activa y fusiona
    silencios contiguos en un único evento de silencio.

    Args:
        actions: Lista de longitud spec.num_steps con la acción en cada corchea.
        spec: Especificación de la frase actual.
        profile: Perfil musical usado para asignar velocidad y articulación.

    Returns:
        Lista ordenada de NoteEvent cuya suma de duraciones equivale a len(actions).
    """
    events: list[NoteEvent] = []
    for step, action in enumerate(actions):
        if action == "HOLD":
            # Se prolonga el evento anterior para representar la continuidad de la nota
            if events and not events[-1].is_rest:
                prev = events[-1]
                events[-1] = NoteEvent(
                    pitch=prev.pitch,
                    start_step=prev.start_step,
                    duration_steps=prev.duration_steps + 1,
                    velocity=prev.velocity,
                    articulation=prev.articulation,
                )
            elif events and events[-1].is_rest:
                # Si no existe una nota que prolongar, el paso se representa como silencio
                prev = events[-1]
                events[-1] = NoteEvent(
                    pitch=None,
                    start_step=prev.start_step,
                    duration_steps=prev.duration_steps + 1,
                )
            else:
                events.append(NoteEvent(pitch=None, start_step=step, duration_steps=1))

        elif action is None:
            # Se agrupan los silencios consecutivos en un único evento
            if events and events[-1].is_rest:
                prev = events[-1]
                events[-1] = NoteEvent(
                    pitch=None,
                    start_step=prev.start_step,
                    duration_steps=prev.duration_steps + 1,
                )
            else:
                events.append(NoteEvent(pitch=None, start_step=step, duration_steps=1))

        else:
            # Cada nuevo ataque incorpora la dinámica y articulación definidas por el perfil
            events.append(
                NoteEvent(
                    pitch=action,
                    start_step=step,
                    duration_steps=1,
                    velocity=profile.velocity_for(step, action, spec),
                    articulation=profile.articulation_for(step, action, spec),
                )
            )

    return events


class PhraseMDP:
    """
    Planificador MDP discreto implementado mediante el algoritmo Value Iteration.

    Attributes:
        profile: Perfil musical que define acciones válidas y función de recompensa.
        gamma: Factor de descuento temporal en (0.0, 1.0].
        theta: Umbral de convergencia para detener Value Iteration.
    """

    def __init__(
        self,
        profile: RewardProfile,
        gamma: float = 0.95,
        theta: float = 1e-4,
    ) -> None:
        """
        Inicializa el planificador MDP.

        Args:
            profile: Instancia de RewardProfile (ej. FormalProfile o ExpressiveProfile).
            gamma: Factor de descuento (valores bajos = recompensa inmediata,
                valores altos = estrategias a largo plazo).
            theta: Tolerancia de convergencia entre iteraciones consecutivas de V(s).

        Raises:
            ValueError: Si gamma no está en (0.0, 1.0] o theta <= 0.
        """
        if not (0.0 < gamma <= 1.0):
            raise ValueError(f"gamma debe estar en (0.0, 1.0], recibido: {gamma}")
        if theta <= 0.0:
            raise ValueError(f"theta debe ser positivo, recibido: {theta}")

        self.profile: RewardProfile = profile
        self.gamma: float = gamma
        self.theta: float = theta

    def _build_state_action_spaces(
        self,
        spec: PhraseSpec,
    ) -> tuple[list[FullState], FullState, list[Action]]:
        """
        Construye los conjuntos finitos de estados y acciones para una frase.

        Args:
            spec: Especificación de la frase objetivo.

        Returns:
            Tupla (non_terminal_states, terminal_state, actions).
        """
        pitches = self.profile.get_action_pitches(spec)
        actions: list[Action] = [None, "HOLD", *pitches]

        pitch_values: list[int | None] = [None, *pitches]

        # Se incluye la nota de partida para contemplar la continuidad con frases anteriores
        if spec.prev_pitch is not None and spec.prev_pitch not in pitch_values:
            pitch_values.append(spec.prev_pitch)

        # Cada estado combina el paso temporal, la última altura y la presencia de sonido
        non_terminal_states: list[FullState] = [
            (step, p, sounding)
            for step in range(spec.num_steps)
            for p in pitch_values
            for sounding in (False, True)
            if not (p is None and sounding)
        ]

        terminal_state: FullState = (spec.num_steps, None, False)
        return non_terminal_states, terminal_state, actions

    def value_iteration(
        self,
        spec: PhraseSpec,
        max_iterations: int = 100,
    ) -> tuple[dict[FullState, float], dict[FullState, Action], int]:
        """
        Ejecuta el algoritmo iterativo Value Iteration hasta convergencia.

        Args:
            spec: Especificación de la frase a planificar.
            max_iterations: Límite de seguridad de iteraciones.

        Returns:
            Tupla (V, policy, iterations) donde:
                - V mapea cada estado a su valor óptimo V*(s).
                - policy mapea cada estado no terminal a su mejor acción pi*(s).
                - iterations es el número de barridos realizados hasta converger.
        """
        states, terminal_state, actions = self._build_state_action_spaces(spec)

        # Se parte de valores nulos para todos los estados, incluido el terminal
        V: dict[FullState, float] = {s: 0.0 for s in states}
        V[terminal_state] = 0.0

        iterations = 0
        for it in range(1, max_iterations + 1):
            iterations = it
            max_delta = 0.0

            # Se trabaja sobre una copia para comparar los valores de dos iteraciones consecutivas
            new_V = V.copy()

            for s in states:
                step, last_pitch, is_sounding = s
                base_state: MDPState = (last_pitch, is_sounding)
                best_val = -math.inf

                for a in actions:
                    r = self.profile.step_reward(step, base_state, a, spec)
                    s_next = transition(s, a, spec.num_steps)
                    val = r + self.gamma * V[s_next]

                    if val > best_val:
                        best_val = val

                new_V[s] = best_val
                max_delta = max(max_delta, abs(best_val - V[s]))

            V = new_V

            # La convergencia se alcanza cuando ningún estado cambia más que la tolerancia establecida
            if max_delta < self.theta:
                break

        # Una vez calculados los valores, se obtiene la acción óptima para cada estado
        policy: dict[FullState, Action] = {}
        for s in states:
            step, last_pitch, is_sounding = s
            base_state = (last_pitch, is_sounding)
            best_action: Action = actions[0]
            best_val = -math.inf

            for a in actions:
                r = self.profile.step_reward(step, base_state, a, spec)
                s_next = transition(s, a, spec.num_steps)
                val = r + self.gamma * V[s_next]

                if val > best_val:
                    best_val = val
                    best_action = a

            policy[s] = best_action

        return V, policy, iterations

    def generate_candidates(
        self,
        spec: PhraseSpec,
        author_id: str,
        num_candidates: int = 1,
        epsilon: float = 0.0,
        seed: int | None = None,
    ) -> list[Phrase]:
        """
        Resuelve el MDP con Value Iteration y extrae una o varias frases candidatas.

        La primera candidata sigue la política óptima pura si epsilon == 0.0.
        Las candidatas adicionales (si num_candidates > 1) aplican exploración
        epsilon-greedy suave sobre la política óptima para aportar diversidad.

        Args:
            spec: Especificación de la frase objetivo.
            author_id: Identificador del agente autor de las frases generadas.
            num_candidates: Número de frases candidatas a devolver (>= 1).
            epsilon: Probabilidad de exploración aleatoria en [0.0, 1.0].
            seed: Semilla aleatoria para reproducibilidad.

        Returns:
            Lista de objetos Phrase ordenados por recompensa acumulada descendente.

        Raises:
            ValueError: Si num_candidates < 1 o epsilon no está en [0.0, 1.0].
        """
        if num_candidates < 1:
            raise ValueError("num_candidates debe ser >= 1.")
        if not (0.0 <= epsilon <= 1.0):
            raise ValueError(f"epsilon debe estar en [0.0, 1.0], recibido: {epsilon}")

        _, policy, iterations = self.value_iteration(spec)
        _, _, actions = self._build_state_action_spaces(spec)
        rng = random.Random(seed)
        init_state: FullState = (0, spec.prev_pitch, False)

        phrases: list[Phrase] = []
        for idx in range(num_candidates):
            # La primera candidata puede seguir la política óptima y las siguientes introducir variaciones
            eff_epsilon = epsilon if (idx == 0 or epsilon > 0.0) else 0.12
            state = init_state
            chosen_actions: list[Action] = []
            total_reward = 0.0

            for step in range(spec.num_steps):
                # Con probabilidad epsilon se explora una acción aleatoria en lugar de seguir la política
                if eff_epsilon > 0.0 and rng.random() < eff_epsilon:
                    action = rng.choice(actions)
                else:
                    action = policy[state]

                base_state: MDPState = (state[1], state[2])
                total_reward += self.profile.step_reward(step, base_state, action, spec)
                chosen_actions.append(action)
                state = transition(state, action, spec.num_steps)

            events = actions_to_events(chosen_actions, spec, self.profile)

            # Se normaliza la recompensa acumulada para obtener una estimación de utilidad entre 0 y 1
            normalized_claim = max(
                0.0, min(1.0, (total_reward / (spec.num_steps * 2.5)) + 0.25)
            )

            phrases.append(
                Phrase(
                    phrase_id=spec.phrase_id,
                    events=events,
                    author_id=author_id,
                    claimed_utility=round(normalized_claim, 4),
                    metadata={
                        "mdp_total_reward": round(total_reward, 3),
                        "gamma": self.gamma,
                        "vi_iterations": iterations,
                    },
                )
            )

        # Las candidatas con mayor recompensa acumulada quedan en primer lugar
        phrases.sort(key=lambda p: p.metadata["mdp_total_reward"], reverse=True)
        return phrases
