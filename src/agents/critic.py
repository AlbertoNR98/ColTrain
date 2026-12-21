# src/agents/critic.py
from __future__ import annotations

import math
from collections import Counter

from src.agents.base import BaseAgent
from src.music.environment import BluesEnvironment
from src.music.models import Phrase, PhraseSpec
from src.music.theory import is_blue_note, is_chord_tone, is_scale_tone


def _normalized_entropy(values: list) -> float:
    """
    Calcula la entropía de Shannon normalizada al rango [0.0, 1.0].

    Args:
        values: Secuencia discreta de símbolos a medir.

    Returns:
        Entropía normalizada en [0.0, 1.0]. Devuelve 0.0 si hay menos de 2 elementos
        o todos los elementos son idénticos.
    """
    n = len(values)
    if n < 2:
        return 0.0

    counts = Counter(values)
    if len(counts) <= 1:
        return 0.0

    entropy = -sum((c / n) * math.log2(c / n) for c in counts.values())
    max_entropy = math.log2(n)

    return min(1.0, entropy / max_entropy) if max_entropy > 0 else 0.0


class CriticAgent(BaseAgent):
    """
    Agente evaluador determinista que valida restricciones y puntúa frases.

    Attributes:
        agent_id: Identificador del agente crítico.
        min_sounded_notes: Número mínimo de notas no silenciosas exigidas por frase.
    """

    def __init__(
        self,
        agent_id: str = "critic_agent",
        min_sounded_notes: int = 2,
    ) -> None:
        """
        Inicializa el agente crítico.

        Args:
            agent_id: Identificador único del crítico.
            min_sounded_notes: Mínimo de notas sonoras requeridas para aceptar una frase.

        Raises:
            ValueError: Si min_sounded_notes < 1.
        """
        super().__init__(agent_id)

        if min_sounded_notes < 1:
            raise ValueError("min_sounded_notes debe ser al menos 1.")

        self.min_sounded_notes: int = min_sounded_notes

    def check_hard_constraints(
        self,
        phrase: Phrase,
        spec: PhraseSpec,
    ) -> tuple[bool, list[str]]:
        """
        Verifica que una frase cumple todas las restricciones estructurales.

        Args:
            phrase: Frase candidata a validar.
            spec: Especificación de la frase objetivo.

        Returns:
            Tupla (es_valida, lista_de_errores), donde es_valida es True si no hay
            ninguna violación de restricciones duras.
        """
        errors: list[str] = []

        # Comprueba que la frase contiene eventos
        if not phrase.events:
            errors.append("La frase no contiene eventos.")
            return False, errors

        # Verifica la duración total
        if phrase.total_steps != spec.num_steps:
            errors.append(
                f"Duración total incorrecta: {phrase.total_steps} != {spec.num_steps}."
            )

        # Valida la duración, posición y altura de cada evento
        expected_step = 0
        for idx, ev in enumerate(phrase.events):
            if ev.duration_steps < 1:
                errors.append(
                    f"Evento {idx} tiene duración inválida ({ev.duration_steps})."
                )

            if ev.start_step != expected_step:
                errors.append(
                    f"Evento {idx} desalineado: start_step={ev.start_step}, esperado={expected_step}."
                )

            expected_step = ev.end_step

            if ev.pitch is not None and not (
                spec.min_pitch <= ev.pitch <= spec.max_pitch
            ):
                errors.append(
                    f"Evento {idx} fuera de rango MIDI [{spec.min_pitch}, {spec.max_pitch}]: {ev.pitch}."
                )

        # Exige un mínimo de notas sonoras
        if len(phrase.sounded_events) < self.min_sounded_notes:
            errors.append(
                f"Demasiados silencios: solo {len(phrase.sounded_events)} notas sonoras "
                f"(mínimo {self.min_sounded_notes})."
            )

        return len(errors) == 0, errors

    def _harmony_score(self, phrase: Phrase, spec: PhraseSpec) -> float:
        """
        Evalúa pertenencia a escala, densidad de notas del acorde y anclaje en pulsos fuertes.

        Args:
            phrase: Frase melódica a evaluar.
            spec: Especificación armónica y rítmica de la frase.

        Returns:
            Puntuación de armonía en [0.0, 1.0].
        """
        sounded = phrase.sounded_events
        if not sounded:
            return 0.0

        in_scale = sum(
            1
            for e in sounded
            if e.pitch is not None and is_scale_tone(e.pitch, spec.scale_pcs)
        )
        scale_ratio = in_scale / len(sounded)

        chord_hits = sum(
            1
            for e in sounded
            if e.pitch is not None
            and is_chord_tone(e.pitch, spec.chords_by_step[e.start_step])
        )
        chord_ratio = chord_hits / len(sounded)

        # Anclaje real en los pulsos fuertes de la frase (pasos 0, 4, 8, 12)
        strong_steps = [
            s for s in range(spec.num_steps) if BluesEnvironment.is_strong_beat(s)
        ]
        events_by_start = {e.start_step: e for e in sounded}

        if strong_steps:
            strong_hits = sum(
                1
                for s in strong_steps
                if s in events_by_start
                and events_by_start[s].pitch is not None
                and is_chord_tone(events_by_start[s].pitch, spec.chords_by_step[s])
            )
            strong_anchor = strong_hits / len(strong_steps)
        else:
            strong_anchor = chord_ratio

        return 0.25 * scale_ratio + 0.40 * chord_ratio + 0.35 * strong_anchor

    def _coherence_score(self, phrase: Phrase, spec: PhraseSpec) -> float:
        """
        Evalúa la suavidad interválica premiando grados conjuntos frente a saltos amplios.

        Args:
            phrase: Frase melódica a evaluar.
            spec: Especificación armónica y rítmica de la frase.

        Returns:
            Puntuación de coherencia melódica en [0.0, 1.0].
        """
        sounded = phrase.sounded_events
        if not sounded:
            return 0.0

        pitches = [e.pitch for e in sounded if e.pitch is not None]
        if spec.prev_pitch is not None:
            pitches = [spec.prev_pitch] + pitches

        if len(pitches) < 2:
            return 0.5

        interval_scores: list[float] = []
        for a, b in zip(pitches, pitches[1:]):
            diff = abs(b - a)
            if 1 <= diff <= 3:
                interval_scores.append(1.0)
            elif 4 <= diff <= 5:
                interval_scores.append(0.60)
            elif 6 <= diff <= 7:
                interval_scores.append(0.30)
            elif diff == 0:
                interval_scores.append(0.40)
            else:
                interval_scores.append(0.10)

        return sum(interval_scores) / len(interval_scores)

    def evaluate(self, phrase: Phrase, spec: PhraseSpec) -> dict[str, float]:
        """
        Calcula el vector de 4 métricas musicales normalizadas en [0.0, 1.0].

        Se valoran: armonía, coherencia, variedad y expresividad.

        Args:
            phrase: Frase melódica a evaluar.
            spec: Especificación armónica y rítmica de la frase.

        Returns:
            Diccionario con las claves 'harmony', 'coherence', 'variety' y 'expressivity',
            todas acotadas en el intervalo [0.0, 1.0].
        """
        sounded = phrase.sounded_events
        if not sounded:
            return {
                "harmony": 0.0,
                "coherence": 0.0,
                "variety": 0.0,
                "expressivity": 0.0,
            }

        # 1. Armonía: escala, notas del acorde y anclaje en tiempos fuertes
        harmony = self._harmony_score(phrase, spec)

        # 2. Coherencia melódica: suavidad de intervalos entre notas consecutivas
        coherence = self._coherence_score(phrase, spec)

        # 3. Variedad: diversidad de alturas y duraciones, medidas mediante entropía
        pitch_entropy = _normalized_entropy([e.pitch for e in sounded])
        dur_entropy = _normalized_entropy([e.duration_steps for e in phrase.events])
        variety = 0.65 * pitch_entropy + 0.35 * dur_entropy

        # 4. Expresividad: blue notes, síncopas, silencios moderados y articulaciones
        blue_ratio = sum(
            1
            for e in sounded
            if e.pitch is not None and is_blue_note(e.pitch, spec.blue_note_pcs)
        ) / len(sounded)
        blue_score = min(1.0, blue_ratio / 0.45)

        sync_ratio = sum(
            1 for e in sounded if not BluesEnvironment.is_on_beat(e.start_step)
        ) / len(sounded)
        sync_score = min(1.0, sync_ratio / 0.40)

        rest_steps = sum(e.duration_steps for e in phrase.events if e.is_rest)
        rest_ratio = rest_steps / max(1, spec.num_steps)

        # Óptimo de silencio expresivo en torno al 20% de la frase
        rest_score = max(0.0, 1.0 - abs(rest_ratio - 0.20) / 0.30)

        artic_ratio = sum(1 for e in sounded if e.articulation != "normal") / len(
            sounded
        )
        artic_score = min(1.0, artic_ratio / 0.30)

        # Combina los cuatro componentes en una única puntuación
        expressivity = (
            0.35 * blue_score
            + 0.30 * sync_score
            + 0.20 * rest_score
            + 0.15 * artic_score
        )

        return {
            "harmony": round(harmony, 4),
            "coherence": round(coherence, 4),
            "variety": round(variety, 4),
            "expressivity": round(expressivity, 4),
        }

    @staticmethod
    def dominates(
        metrics_a: dict[str, float],
        metrics_b: dict[str, float],
        keys: tuple[str, ...] = ("harmony", "coherence", "variety", "expressivity"),
        eps: float = 1e-9,
    ) -> bool:
        """
        Determina si una propuesta es mejor que otra según el criterio de Pareto.

        Una propuesta domina a otra cuando no obtiene peores resultados en ninguna
        métrica y consigue un resultado estrictamente mejor en al menos una.

        Args:
            metrics_a: Métricas de la primera propuesta.
            metrics_b: Métricas de la propuesta con la que se compara.
            keys: Métricas que se tendrán en cuenta en la comparación.
            eps: Margen de tolerancia para evitar diferencias por precisión numérica.

        Returns:
            True si A domina a B, False si no se cumple esta condición.
        """
        # A debe igualar o superar a B en todas las métricas consideradas
        no_worse = all(metrics_a[k] >= metrics_b[k] - eps for k in keys)

        # Además, debe ser estrictamente mejor en al menos una de ellas
        strictly_better = any(metrics_a[k] > metrics_b[k] + eps for k in keys)

        return no_worse and strictly_better

    def pareto_front(
        self,
        evaluated: list[tuple[str, Phrase, dict[str, float]]],
        keys: tuple[str, ...] = ("harmony", "coherence", "variety", "expressivity"),
    ) -> list[tuple[str, Phrase, dict[str, float]]]:
        """
        Obtiene las propuestas que no están dominadas por ninguna otra.

        Args:
            evaluated: Propuestas evaluadas, cada una con el identificador del agente,
                la frase generada y sus métricas.
            keys: Métricas utilizadas para comparar las propuestas.

        Returns:
            Lista de propuestas no dominadas, manteniendo el orden original.
        """
        front: list[tuple[str, Phrase, dict[str, float]]] = []

        # Se comprueba cada propuesta frente a todas las demás
        for idx, item_a in enumerate(evaluated):
            metrics_a = item_a[2]

            # Una propuesta queda descartada si existe otra que la domina
            is_dominated = any(
                idx != other_idx and self.dominates(item_b[2], metrics_a, keys=keys)
                for other_idx, item_b in enumerate(evaluated)
            )

            # Se conservan las propuestas que ofrecen un equilibrio propio entre métricas
            if not is_dominated:
                front.append(item_a)

        return front
