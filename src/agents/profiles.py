# src/agents/profiles.py
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Literal, Union

from src.music.environment import BluesEnvironment
from src.music.models import Articulation, PhraseSpec
from src.music.theory import (
    get_agent_scale_pcs,
    is_blue_note,
    is_chord_tone,
    pitches_in_range,
)

# Tipos de estado y acción compartidos por el MDP y Q-Learning
MDPState = tuple[int | None, bool]  # (last_pitch, is_sounding)
Action = Union[int, Literal["HOLD"], None]  # Nota MIDI, mantener nota o silencio


class RewardProfile(ABC):
    """
    Interfaz base que define la escala preferida y función de recompensa de un solista.

    Attributes:
        style_name: Nombre del estilo musical ('formal' o 'expressive').
    """

    def __init__(self, style_name: str) -> None:
        """
        Inicializa el perfil con su identificador de estilo.

        Args:
            style_name: Clave de estilo registrada en AGENT_PREFERRED_SCALES.
        """
        self.style_name: str = style_name

    def get_action_pitches(self, spec: PhraseSpec) -> list[int]:
        """
        Obtiene el conjunto de notas MIDI que este perfil considera como acciones.

        Combina la escala preferida del agente con las notas de los acordes
        presentes en la frase, acotadas al rango MIDI de la especificación.

        Args:
            spec: Especificación de la frase actual.

        Returns:
            Lista ordenada ascendentemente de números MIDI utilizables como acción.
        """
        # Se combinan los grados de la escala preferida y las notas de los acordes
        preferred_pcs = set(get_agent_scale_pcs(self.style_name, spec.tonic, spec.mode))
        for chord in spec.chords_by_step:
            preferred_pcs.update(chord.pitch_classes)

        # Se generan las notas MIDI correspondientes dentro del rango permitido
        return pitches_in_range(
            frozenset(preferred_pcs), spec.min_pitch, spec.max_pitch
        )

    @abstractmethod
    def step_reward(
        self,
        step: int,
        state: MDPState,
        action: Action,
        spec: PhraseSpec,
    ) -> float:
        """
        Calcula la recompensa inmediata R(t, s, a) de ejecutar una acción en un paso.

        Args:
            step: Índice de paso dentro de la frase (0..spec.num_steps - 1).
            state: Estado actual (last_pitch, is_sounding).
            action: Acción elegida (pitch MIDI, 'HOLD' para sostener o None para silencio).
            spec: Especificación armónica y rítmica de la frase.

        Returns:
            Valor escalar de recompensa inmediata.
        """

    def articulation_for(
        self,
        step: int,
        pitch: int,
        spec: PhraseSpec,
    ) -> Articulation:
        """
        Determina la articulación MIDI asociada a una nota generada.

        Args:
            step: Paso de inicio de la nota dentro de la frase.
            pitch: Número MIDI de la nota.
            spec: Especificación de la frase actual.

        Returns:
            Articulación musical ('normal', 'bend' o 'vibrato').
        """
        # Por defecto, los perfiles utilizan una articulación convencional
        return "normal"

    def velocity_for(self, step: int, pitch: int, spec: PhraseSpec) -> int:
        """
        Determina la intensidad MIDI (velocity) de una nota generada.

        Args:
            step: Paso de inicio de la nota dentro de la frase.
            pitch: Número MIDI de la nota.
            spec: Especificación de la frase actual.

        Returns:
            Entero en [0, 127] representando la intensidad de ataque.
        """
        # Se acentúan los ataques que coinciden con pulsos fuertes
        return 90 if BluesEnvironment.is_strong_beat(step) else 80


class FormalProfile(RewardProfile):
    """
    Perfil conservador orientado a estabilidad armónica y suavidad melódica.
    """

    # Contorno relativo en semitonos respecto al centro del registro (16 corcheas)
    _CONTOUR_OFFSETS: tuple[int, ...] = (
        -4,
        -4,
        -2,
        -2,
        0,
        1,
        2,
        2,
        3,
        3,
        1,
        0,
        -1,
        -2,
        -4,
        -4,
    )

    def __init__(self) -> None:
        """
        Inicializa el perfil formal.
        """
        super().__init__(style_name="formal")

    def step_reward(
        self,
        step: int,
        state: MDPState,
        action: Action,
        spec: PhraseSpec,
    ) -> float:
        """
        Evalúa una transición premiando notas del acorde, grados conjuntos y resolución.

        Args:
            step: Paso actual de la frase (0..15).
            state: Tupla (last_pitch, is_sounding).
            action: Acción elegida (pitch MIDI, 'HOLD' o None).
            spec: Especificación de la frase.

        Returns:
            Recompensa inmediata para el perfil formal.
        """
        last_pitch, is_sounding = state
        chord = spec.chords_by_step[step]
        is_strong = BluesEnvironment.is_strong_beat(step)
        is_on_beat = BluesEnvironment.is_on_beat(step)
        is_cadence = step >= spec.num_steps - 4  # Último medio compás (resolución)

        # Caso 1: Sostener nota activa ('HOLD') -> fomenta negras y cierre sostenido
        if action == "HOLD":
            if not is_sounding or last_pitch is None:
                return -2.0  # No tiene sentido mantener una nota inexistente
            if is_cadence and is_chord_tone(last_pitch, chord):
                return 3.6  # Nota larga de resolución al final de la frase
            if not is_on_beat and step not in (5, 11):
                return (
                    3.2  # Sostener en contratiempo convierte corcheas en negras limpias
                )
            if step == 8:
                return -1.0  # Prefiere un nuevo ataque al comienzo del segundo compás
            return 0.6

        # Caso 2: Silencio (None) -> solo un breve respiro al final del primer compás
        if action is None:
            if step == 7 and is_sounding:
                return 3.0
            return -1.8

        # Caso 3: Ataque de nueva nota MIDI (int)
        pitch = action
        reward = 0.0

        # Armonía: se priorizan las notas pertenecientes al acorde actual
        pc = pitch % 12
        is_root = pc == chord.root_pc
        if is_chord_tone(pitch, chord):
            reward += 2.2 if is_strong else 1.0
            if is_root and (is_strong or step >= spec.num_steps - 4):
                reward += 0.6
        else:
            reward += -1.2 if is_strong else 0.35

        # Evita abusar de blue notes ajenas al acorde en el estilo formal
        if is_blue_note(pitch, spec.blue_note_pcs) and not is_chord_tone(pitch, chord):
            reward -= 0.7

        # Ritmo: se favorecen los ataques coincidentes con el pulso de negra
        if is_on_beat:
            reward += 0.9
        elif step in (5, 11):
            reward += 0.5
        else:
            reward -= 0.8

        # Resolución en el cierre de la frase (paso 12-13)
        if step == spec.num_steps - 4 and is_chord_tone(pitch, chord):
            reward += 1.4

        # Coherencia interválica: se premian los movimientos melódicos pequeños para mantener la continuidad
        if last_pitch is not None:
            diff = abs(pitch - last_pitch)
            if 1 <= diff <= 3:
                reward += 1.4
            elif 4 <= diff <= 5:
                reward += 0.5
            elif diff == 0:
                reward -= 1.4
            else:
                reward -= 1.8

        # Contorno melódico suave para evitar oscilaciones de 2 notas
        mid_pitch = (spec.min_pitch + spec.max_pitch) // 2
        target_pitch = (
            mid_pitch + self._CONTOUR_OFFSETS[step % len(self._CONTOUR_OFFSETS)]
        )
        reward -= 0.22 * abs(pitch - target_pitch)

        return reward


class ExpressiveProfile(RewardProfile):
    """
    Perfil expresivo orientado a blue notes, síncopas, silencios y articulación.
    """

    # Tres contornos direccionales (en semitonos respecto al centro) para variar entre frases
    _CONTOUR_PATTERNS: tuple[tuple[int, ...], ...] = (
        # Patrón 0: llamada ascendente con caída final
        (-3, -2, -2, 0, 2, 5, 5, 5, 7, 9, 9, 7, 5, 3, 2, 2),
        # Patrón 1: pico agudo temprano y descenso progresivo
        (2, 5, 5, 8, 10, 9, 9, 9, 7, 5, 5, 3, 2, 0, -2, -2),
        # Patrón 2: arranque grave, salto al clímax en compás 2 y resolución media
        (-5, -4, -4, -1, 1, 3, 3, 3, 8, 11, 11, 8, 6, 4, 2, 2),
    )

    def __init__(self) -> None:
        """
        Inicializa el perfil expresivo.
        """
        super().__init__(style_name="expressive")

    def step_reward(
        self,
        step: int,
        state: MDPState,
        action: Action,
        spec: PhraseSpec,
    ) -> float:
        """
        Evalúa una transición premiando blue notes, síncopas, aire y resolución final.

        Args:
            step: Paso actual de la frase (0..15).
            state: Tupla (last_pitch, is_sounding).
            action: Acción elegida (pitch MIDI, 'HOLD' o None).
            spec: Especificación de la frase.

        Returns:
            Recompensa inmediata para el perfil expresivo.
        """
        last_pitch, is_sounding = state
        chord = spec.chords_by_step[step]
        is_strong = BluesEnvironment.is_strong_beat(step)
        is_on_beat = BluesEnvironment.is_on_beat(step)

        # Caso 1: Sostener nota activa ('HOLD') -> en pulso par crea síncopa ligada desde contratiempo
        if action == "HOLD":
            if not is_sounding or last_pitch is None:
                return -1.5

            # Se favorecen las notas del acorde y las blue notes durante la cadencia
            if step in (2, 10, 14, 15):
                bonus = (
                    0.6
                    if (
                        is_blue_note(last_pitch, spec.blue_note_pcs)
                        or is_chord_tone(last_pitch, chord)
                    )
                    else 0.0
                )
                return 3.4 + bonus
            return 0.3

        # Caso 2: Silencio expresivo (None) -> respiración fraseada típica del blues
        if action is None:
            if step in (0, 6, 7, 12):
                return 3.3
            return -1.2

        # Caso 3: Ataque de nueva nota MIDI (int)
        pitch = action
        reward = 0.0

        # Blue notes acentuadas en contratiempo para evitar rebote continuo entre ellas
        if is_blue_note(pitch, spec.blue_note_pcs):
            reward += 1.15 if not is_on_beat else 0.35
        if is_chord_tone(pitch, chord):
            reward += 0.90 if is_strong else 0.40

        # Síncopa: se favorecen los ataques fuera del pulso principal
        if not is_on_beat:
            reward += 1.15
        else:
            reward -= 0.25

        # Movimiento melódico: se permiten saltos moderados para aportar expresividad
        if last_pitch is not None:
            diff = abs(pitch - last_pitch)
            if 4 <= diff <= 6:
                reward += 1.15
            elif 1 <= diff <= 3:
                reward += 0.95
            elif diff == 7:
                reward += 0.75
            elif diff == 0:
                reward -= 1.60
            elif 8 <= diff <= 10:
                reward -= 0.30
            else:
                reward -= 1.60

        # Contorno direccional con peso suficiente para guiar el fraseo y romper el ping-pong
        mid_pitch = (spec.min_pitch + spec.max_pitch) // 2
        contour = self._CONTOUR_PATTERNS[spec.phrase_id % len(self._CONTOUR_PATTERNS)]
        target_pitch = mid_pitch + contour[step % len(contour)]
        reward -= 0.45 * abs(pitch - target_pitch)

        return reward

    def articulation_for(
        self,
        step: int,
        pitch: int,
        spec: PhraseSpec,
    ) -> Articulation:
        """
        Asigna bend a las blue notes y vibrato a las notas de cierre de frase.

        Args:
            step: Paso de inicio de la nota dentro de la frase.
            pitch: Número MIDI de la nota.
            spec: Especificación de la frase actual.

        Returns:
            'bend' si es una blue note, 'vibrato' en el cierre, o 'normal'.
        """
        # Las blue notes reciben prioridad para aplicar la articulación bend
        if is_blue_note(pitch, spec.blue_note_pcs):
            return "bend"

        # El vibrato se reserva para las notas próximas al final de la frase
        if step >= spec.num_steps - 4:
            return "vibrato"

        return "normal"

    def velocity_for(self, step: int, pitch: int, spec: PhraseSpec) -> int:
        """
        Acentúa ataques sincopados y blue notes para dar dinámica expresiva.

        Args:
            step: Paso de inicio de la nota dentro de la frase.
            pitch: Número MIDI de la nota.
            spec: Especificación de la frase actual.

        Returns:
            Intensidad MIDI acentuada en síncopas y blue notes.
        """
        # Las blue notes reciben el acento de mayor intensidad
        if is_blue_note(pitch, spec.blue_note_pcs):
            return 102

        # Los ataques sincopados reciben mayor intensidad que los ataques a tiempo
        return 95 if not BluesEnvironment.is_on_beat(step) else 82
