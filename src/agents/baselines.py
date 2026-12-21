# src/agents/baselines.py
from __future__ import annotations

import random

from src.agents.base import BaseSoloist
from src.music.environment import BluesEnvironment
from src.music.models import NoteEvent, Phrase, PhraseSpec
from src.music.theory import get_agent_scale_pcs, pitches_in_range


class RandomAgent(BaseSoloist):
    """
    Agente base que genera notas y silencios completamente al azar.

    Attributes:
        agent_id: Identificador del agente.
        rest_prob: Probabilidad de emitir un silencio en cada paso.
        rng: Generador de números pseudoaleatorios propio para reproducibilidad.
    """

    def __init__(
        self,
        agent_id: str = "random_agent",
        rest_prob: float = 0.2,
        seed: int | None = None,
    ) -> None:
        """
        Inicializa el agente aleatorio.

        Args:
            agent_id: Identificador único del agente.
            rest_prob: Probabilidad de silencio en cada decisión (entre 0 y 1).
                Por defecto, 0.2.
            seed: Semilla aleatoria opcional para reproducibilidad.

        Raises:
            ValueError: Si rest_prob está fuera del intervalo [0, 1].
        """
        super().__init__(agent_id)

        if not (0.0 <= rest_prob <= 1.0):
            raise ValueError(f"rest_prob debe estar en [0, 1]. Recibido: {rest_prob}")

        self.rest_prob: float = rest_prob
        self.rng: random.Random = random.Random(seed)

    def generate_phrase(self, spec: PhraseSpec) -> Phrase:
        """
        Genera una frase con alturas y duraciones aleatorias dentro del rango MIDI.

        Args:
            spec: Especificación de la frase a rellenar.

        Returns:
            Frase de duración exacta spec.num_steps generada aleatoriamente.
        """
        events: list[NoteEvent] = []
        step = 0

        # Construcción progresiva de la frase
        while step < spec.num_steps:
            remaining = spec.num_steps - step

            # Determina la duración del evento
            duration = min(remaining, self.rng.choice([1, 2, 2, 4]))

            # Decide si es un silencio o no. Si no lo es, le asigna una altura MIDI (nota)
            if self.rng.random() < self.rest_prob:
                pitch = None
            else:
                pitch = self.rng.randint(spec.min_pitch, spec.max_pitch)

            # Crea y ubica temporalmente el evento
            events.append(
                NoteEvent(
                    pitch=pitch,
                    start_step=step,
                    duration_steps=duration,
                    velocity=self.rng.randint(70, 100),
                )
            )

            step += duration

        return Phrase(
            phrase_id=spec.phrase_id,
            events=events,
            author_id=self.agent_id,
            claimed_utility=0.5,
        )


class ReactiveFormalAgent(BaseSoloist):
    """
    Agente reactivo simple que decide paso a paso mediante reglas locales.

    En tiempos fuertes, prioriza notas del acorde y, en tiempos débiles,
    utiliza notas de su escala preferida. También favorece movimientos
    melódicos cercanos a la última nota generada.

    Attributes:
        agent_id: Identificador del agente.
        rng: Generador pseudoaleatorio para desempates controlados.
    """

    def __init__(
        self,
        agent_id: str = "reactive_formal",
        seed: int | None = None,
    ) -> None:
        """
        Inicializa el agente reactivo formal.

        Args:
            agent_id: Identificador único del agente.
            seed: Semilla aleatoria opcional para desempates.
        """
        super().__init__(agent_id)
        self.rng: random.Random = random.Random(seed)

    def generate_phrase(self, spec: PhraseSpec) -> Phrase:
        """
        Genera una frase aplicando reglas reactivas de selección melódica.

        Utiliza la información tonal y armónica disponible en cada paso,
        sin realizar planificación sobre los pasos futuros.

        Args:
            spec: Especificación de la frase actual.

        Returns:
            Frase válida de duración spec.num_steps coherente con el acorde local.
        """
        # Obtiene las notas de la escala preferida según tonalidad y modalidad
        preferred_pcs = get_agent_scale_pcs("formal", spec.tonic, spec.mode)
        scale_pitches = pitches_in_range(preferred_pcs, spec.min_pitch, spec.max_pitch)

        # Utiliza la última nota anterior o el centro del registro como referencia
        last_pitch = (
            spec.prev_pitch
            if spec.prev_pitch is not None
            else (spec.min_pitch + spec.max_pitch) // 2
        )

        events: list[NoteEvent] = []
        step = 0

        # Construye la frase secuencialmente
        while step < spec.num_steps:
            remaining = spec.num_steps - step
            chord = spec.chords_by_step[step]

            # Regla simple de duración: negras (2 pasos) salvo al final de la frase
            duration = min(remaining, 2 if remaining > 2 else remaining)

            # Silencio breve ocasional en tiempo débil para dar aire
            if not BluesEnvironment.is_strong_beat(step) and self.rng.random() < 0.15:
                events.append(
                    NoteEvent(pitch=None, start_step=step, duration_steps=duration)
                )
                step += duration
                continue

            # En tiempos fuertes, utiliza notas del acorde
            # En débiles, de la escala
            if BluesEnvironment.is_strong_beat(step):
                candidates = pitches_in_range(
                    chord.pitch_classes, spec.min_pitch, spec.max_pitch
                )
            else:
                candidates = scale_pitches

            # Elige entre las 3 notas más cercanas a la anterior para evitar saltos bruscos
            nearest = sorted(candidates, key=lambda p: (abs(p - last_pitch), p))[:3]
            # Evita repetir siempre la misma nota si hay alternativas cercanas
            non_repeating = [p for p in nearest if p != last_pitch] or nearest
            chosen = self.rng.choice(non_repeating)

            # Crea y sitúa el evento
            events.append(
                NoteEvent(
                    pitch=chosen,
                    start_step=step,
                    duration_steps=duration,
                    velocity=90 if BluesEnvironment.is_strong_beat(step) else 80,
                )
            )

            # Actualiza la referencia melódica para el siguiente evento
            last_pitch = chosen
            step += duration

        return Phrase(
            phrase_id=spec.phrase_id,
            events=events,
            author_id=self.agent_id,
            claimed_utility=0.65,
        )
