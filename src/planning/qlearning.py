# src/planning/qlearning.py
from __future__ import annotations

import random

from src.agents.profiles import Action, MDPState, RewardProfile
from src.music.models import Phrase, PhraseSpec
from src.planning.mdp import FullState, actions_to_events, transition


class QLearningPlanner:
    """
    Planificador basado en Q-Learning con exploración epsilon-greedy.

    Attributes:
        profile: Perfil musical que actúa como señal de recompensa del entorno.
        alpha: Tasa de aprendizaje en (0.0, 1.0].
        gamma: Factor de descuento temporal en (0.0, 1.0].
        epsilon: Probabilidad inicial de exploración aleatoria en [0.0, 1.0].
        epsilon_decay: Factor multiplicativo de decaimiento de epsilon por episodio.
        min_epsilon: Valor mínimo de epsilon durante el entrenamiento.
        episodes: Número de episodios de entrenamiento por frase.
    """

    def __init__(
        self,
        profile: RewardProfile,
        alpha: float = 0.25,
        gamma: float = 0.95,
        epsilon: float = 0.40,
        epsilon_decay: float = 0.996,
        min_epsilon: float = 0.05,
        episodes: int = 1500,
    ) -> None:
        """
        Inicializa el aprendiz Q-Learning.

        Args:
            profile: Perfil musical que provee la recompensa tras cada acción.
            alpha: Tasa de aprendizaje para la actualización de Q(s, a).
            gamma: Factor de descuento de recompensas futuras.
            epsilon: Probabilidad inicial de elegir una acción aleatoria.
            epsilon_decay: Decaimiento exponencial de epsilon tras cada episodio.
            min_epsilon: Límite inferior de exploración durante el entrenamiento.
            episodes: Número total de episodios de entrenamiento por frase.

        Raises:
            ValueError: Si algún hiperparámetro está fuera de su rango válido.
        """
        if not (0.0 < alpha <= 1.0):
            raise ValueError(f"alpha debe estar en (0.0, 1.0]. Recibido: {alpha}")
        if not (0.0 < gamma <= 1.0):
            raise ValueError(f"gamma debe estar en (0.0, 1.0]. Recibido: {gamma}")
        if not (0.0 <= epsilon <= 1.0):
            raise ValueError(f"epsilon debe estar en [0.0, 1.0]. Recibido: {epsilon}")
        if episodes < 1:
            raise ValueError(f"episodes debe ser >= 1. Recibido: {episodes}")

        self.profile: RewardProfile = profile
        self.alpha: float = alpha
        self.gamma: float = gamma
        self.epsilon: float = epsilon
        self.epsilon_decay: float = epsilon_decay
        self.min_epsilon: float = min_epsilon
        self.episodes: int = episodes

    def train(
        self,
        spec: PhraseSpec,
        seed: int | None = None,
    ) -> tuple[dict[FullState, dict[Action, float]], list[float], list[Action]]:
        """
        Entrena la tabla Q(s, a) interactuando por episodios con la frase.

        Args:
            spec: Especificación de la frase sobre la que se entrena.
            seed: Semilla aleatoria para reproducibilidad del entrenamiento.

        Returns:
            Tupla (q_table, episode_rewards, actions) donde:
                - q_table mapea cada estado visitado a un diccionario {acción: valor Q}.
                - episode_rewards contiene la recompensa total obtenida en cada episodio.
                - actions es la lista de acciones disponibles.
        """
        rng = random.Random(seed)
        pitches = self.profile.get_action_pitches(spec)
        actions: list[Action] = [None, "HOLD", *pitches]

        q_table: dict[FullState, dict[Action, float]] = {}
        episode_rewards: list[float] = []
        eps = self.epsilon
        init_state: FullState = (0, spec.prev_pitch, False)

        for _ in range(self.episodes):
            state = init_state
            total_reward = 0.0

            for step in range(spec.num_steps):
                # Los estados se incorporan a la tabla cuando aparecen por primera vez
                if state not in q_table:
                    q_table[state] = {a: 0.0 for a in actions}

                # Epsilon-greedy equilibra la exploración de nuevas acciones con el aprovechamiento de lo aprendido
                if rng.random() < eps:
                    action = rng.choice(actions)
                else:
                    q_s = q_table[state]
                    best_val = max(q_s.values())
                    best_actions = [
                        a for a, v in q_s.items() if abs(v - best_val) < 1e-9
                    ]
                    action = rng.choice(best_actions)

                base_state: MDPState = (state[1], state[2])
                reward = self.profile.step_reward(step, base_state, action, spec)
                next_state = transition(state, action, spec.num_steps)

                # El estado terminal no tiene recompensa futura
                if next_state[0] >= spec.num_steps:
                    max_next_q = 0.0
                else:
                    # Se inicializan los estados sucesores antes de consultar sus valores Q
                    if next_state not in q_table:
                        q_table[next_state] = {a: 0.0 for a in actions}
                    max_next_q = max(q_table[next_state].values())

                # Actualización de Q-Learning mediante la recompensa y la mejor estimación del estado siguiente
                old_q = q_table[state][action]
                q_table[state][action] = old_q + self.alpha * (
                    reward + self.gamma * max_next_q - old_q
                )

                total_reward += reward
                state = next_state

            episode_rewards.append(total_reward)

            # Se reduce progresivamente la exploración sin bajar del mínimo establecido
            eps = max(self.min_epsilon, eps * self.epsilon_decay)

        return q_table, episode_rewards, actions

    def generate_candidates(
        self,
        spec: PhraseSpec,
        author_id: str,
        num_candidates: int = 1,
        epsilon: float = 0.0,
        seed: int | None = None,
    ) -> list[Phrase]:
        """
        Entrena Q-Learning y extrae una o varias frases siguiendo la tabla Q aprendida.

        Args:
            spec: Especificación de la frase objetivo.
            author_id: Identificador del agente autor.
            num_candidates: Número de frases candidatas a generar (>= 1).
            epsilon: Exploración al extraer la política final (0.0 = voraz).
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

        q_table, episode_rewards, actions = self.train(spec, seed=seed)
        rng = random.Random(None if seed is None else seed + 10_000)
        init_state: FullState = (0, spec.prev_pitch, False)

        phrases: list[Phrase] = []
        for idx in range(num_candidates):
            # Las candidatas adicionales incorporan exploración para obtener alternativas a la política aprendida
            eff_eps = epsilon if (idx == 0 or epsilon > 0.0) else 0.12
            state = init_state
            chosen_actions: list[Action] = []
            total_reward = 0.0

            for step in range(spec.num_steps):
                # Se explora una acción aleatoria o se selecciona una de las mejores según la tabla Q
                if (eff_eps > 0.0 and rng.random() < eff_eps) or state not in q_table:
                    action = rng.choice(actions)
                else:
                    q_s = q_table[state]
                    best_val = max(q_s.values())
                    best_actions = [
                        a for a, v in q_s.items() if abs(v - best_val) < 1e-9
                    ]
                    action = rng.choice(best_actions)

                base_state: MDPState = (state[1], state[2])
                total_reward += self.profile.step_reward(step, base_state, action, spec)
                chosen_actions.append(action)
                state = transition(state, action, spec.num_steps)

            events = actions_to_events(chosen_actions, spec, self.profile)

            # Se transforma la recompensa acumulada en una estimación normalizada de utilidad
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
                        "ql_total_reward": round(total_reward, 3),
                        "gamma": self.gamma,
                        "episodes": self.episodes,
                        "episode_rewards": episode_rewards,
                    },
                )
            )

        # Se priorizan las frases con mayor recompensa acumulada
        phrases.sort(key=lambda p: p.metadata["ql_total_reward"], reverse=True)
        return phrases
