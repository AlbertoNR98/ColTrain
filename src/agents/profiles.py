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
    is_scale_tone,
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
        Determina la intensidad MIDI con arco dinámico progresivo a lo largo del solo.

        Args:
            step: Paso de inicio de la nota dentro de la frase.
            pitch: Número MIDI de la nota.
            spec: Especificación de la frase actual.

        Returns:
            Entero en [0, 127] representando la intensidad de ataque.
        """
        # Arco de volumen por frase (frases 1..6): apertura -> crecimiento -> clímax -> cierre
        phrase_arc = (-10, -4, +4, +10, +16, -2)
        base = 78 + phrase_arc[spec.phrase_id % len(phrase_arc)]

        if BluesEnvironment.is_strong_beat(step):
            vel = base + 12
        elif BluesEnvironment.is_on_beat(step):
            vel = base + 2
        else:
            vel = base - 10  # Notas de paso más suaves para crear contraste

        return max(45, min(122, vel))


class FormalProfile(RewardProfile):
    """
    Perfil conservador orientado a estabilidad armónica y suavidad melódica.
    """

    # 6 contornos diferenciados (uno por cada frase del blues de 12 compases)
    # para evitar que las frases sobre el mismo acorde suenen en bucle.
    _CONTOUR_PATTERNS: tuple[tuple[int, ...], ...] = (
        # Frase 1 (I7): exposición ascendente y reposo en el registro grave-medio
        (-4, -4, -2, -2, 0, 1, 2, 2, 2, 0, -2, -2, -4, -4, -4, -4),
        # Frase 2 (I7): respuesta desde el centro subiendo y resolviendo estable
        (0, 0, 2, 3, 5, 5, 3, 3, 2, 0, -1, -2, 0, 0, 0, 0),
        # Frase 3 (IV7): elevación hacia la subdominante y vuelta gradual
        (-2, -2, 0, 2, 4, 4, 5, 5, 4, 2, 0, -1, -2, -2, -2, -2),
        # Frase 4 (I7): arco descendente con recuperación central
        (3, 3, 2, 0, -2, -2, 0, 0, 2, 4, 3, 2, 0, 0, 0, 0),
        # Frase 5 (V7-IV7): pico en la dominante y descenso hacia la subdominante
        (5, 5, 4, 2, 4, 2, 0, 0, 2, 1, 0, -2, -3, -3, -3, -3),
        # Frase 6 (I7-V7): cierre melódico descendente hacia la tónica
        (2, 2, 0, -2, -3, -3, -2, -2, 0, -2, -4, -4, -5, -5, -5, -5),
    )

    # Plantillas rítmicas por frase: (pasos_silencio, pasos_corchea_paso, inicio_cadencia)
    _RHYTHM_TEMPLATES: tuple[tuple[tuple[int, ...], tuple[int, ...], int], ...] = (
        ((7,), (5, 11), 12),
        ((6, 7), (3, 10), 13),
        ((8,), (5, 11), 12),
        ((7,), (1, 9), 13),
        ((6,), (3, 11), 12),
        ((7, 8), (5,), 12),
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

        # Selecciona la plantilla rítmica correspondiente a la frase actual
        rest_steps, passing_steps, cadence_start = self._RHYTHM_TEMPLATES[
            spec.phrase_id % len(self._RHYTHM_TEMPLATES)
        ]
        is_cadence = step >= cadence_start  # Tramo final de resolución de la frase
        is_final_phrase = spec.phrase_id == 5

        # Grados estables e inestables relativos al acorde actual
        root_pc = chord.root_pc
        fifth_pc = (chord.root_pc + 7) % 12
        flat7_pc = (chord.root_pc + 10) % 12

        # Caso 1: Silencio (None) -> breve respiro de fraseo en los pasos designados
        if action is None:
            if step in rest_steps:
                return 3.8
            return -2.0

        # Caso 2: Sostener nota activa ('HOLD') -> fomenta negras y cierre firme en tónica/5ª
        if action == "HOLD":
            if not is_sounding or last_pitch is None:
                return -2.2  # No tiene sentido mantener una nota inexistente
            if step in rest_steps:
                return -0.5  # Cede el paso al silencio para que la frase respire
            if is_cadence:
                last_pc = last_pitch % 12
                if last_pc == root_pc:
                    return 4.5 if is_final_phrase else 4.1
                if last_pc == fifth_pc:
                    return 3.0 if is_final_phrase else 3.7
                if last_pc == flat7_pc:
                    return 1.2  # Evita dejar la frase colgada en la séptima menor
                if is_chord_tone(last_pitch, chord):
                    return 2.6
                return -1.2
            if not is_on_beat and step not in passing_steps:
                return (
                    3.0  # Sostener en contratiempo convierte corcheas en negras limpias
                )
            if step == 8:
                return -1.0  # Prefiere un nuevo ataque al comienzo del segundo compás
            return 0.4

        # Caso 3: Ataque de nueva nota MIDI (int)
        pitch = action
        reward = 0.0

        # Penaliza notas ajenas tanto a la escala como al acorde actual
        in_chord = is_chord_tone(pitch, chord)
        in_scale = is_scale_tone(pitch, spec.scale_pcs)
        if not in_chord and not in_scale:
            reward -= 2.6

        # Armonía: se priorizan las notas pertenecientes al acorde actual
        pc = pitch % 12
        is_root = pc == root_pc
        is_fifth = pc == fifth_pc
        if in_chord:
            reward += 2.3 if is_strong else 1.0
            if is_root and is_strong:
                reward += 0.65
        else:
            reward += -1.3 if is_strong else 0.3

        # Evita abusar de blue notes ajenas al acorde en el estilo formal
        if is_blue_note(pitch, spec.blue_note_pcs) and not in_chord:
            reward -= 0.85

        # Ritmo: se favorecen los ataques coincidentes con el pulso de negra
        if is_on_beat:
            reward += 0.9
        elif step in passing_steps:
            reward += 0.65
        else:
            reward -= 0.85

        # Resolución cadencial firme en tónica o quinta (evitando acabar en 7ª menor)
        if step == cadence_start:
            if is_root:
                reward += 3.2 if is_final_phrase else 2.4
            elif is_fifth:
                reward += 0.9 if is_final_phrase else 1.6
            elif pc == flat7_pc:
                reward -= 0.9
            elif in_chord:
                reward += 0.6
            else:
                reward -= 1.8

        # Coherencia interválica: prioriza tonos, terceras menores/mayores y cuartas idiomáticas
        if last_pitch is not None:
            diff = abs(pitch - last_pitch)
            if diff in (2, 3):
                reward += 1.55
            elif diff == 4:
                reward += 1.10
            elif diff == 1:
                reward += 0.85
            elif diff == 5:
                reward += 0.70
            elif diff == 0:
                reward -= 0.95
            else:
                reward -= 1.85

        # Contorno melódico suave; se relaja en la cadencia para no desviar la nota final
        mid_pitch = (spec.min_pitch + spec.max_pitch) // 2
        contour = self._CONTOUR_PATTERNS[spec.phrase_id % len(self._CONTOUR_PATTERNS)]
        target_pitch = mid_pitch + contour[step % len(contour)]
        contour_weight = 0.06 if is_cadence else 0.24
        reward -= contour_weight * abs(pitch - target_pitch)

        return reward

    def articulation_for(
        self,
        step: int,
        pitch: int,
        spec: PhraseSpec,
    ) -> Articulation:
        """
        Mantiene articulación limpia y clásica en el perfil formal.

        Args:
            step: Paso de inicio de la nota dentro de la frase.
            pitch: Número MIDI de la nota.
            spec: Especificación de la frase actual.

        Returns:
            Siempre 'normal' para el estilo formal.
        """
        return "normal"


class ExpressiveProfile(RewardProfile):
    """
    Perfil expresivo orientado a blue notes, síncopas, silencios y articulación.
    """

    # 6 contornos cantables (en semitonos respecto al centro) dentro de un registro natural
    _CONTOUR_PATTERNS: tuple[tuple[int, ...], ...] = (
        # Frase 1: llamada ascendente moderada con caída relajada
        (-2, -1, 0, 1, 3, 3, 2, 2, 4, 5, 5, 3, 1, 0, -2, -2),
        # Frase 2: pico temprano y descenso progresivo
        (2, 3, 5, 5, 3, 2, 0, 0, 3, 2, 0, -1, -2, -2, -2, -2),
        # Frase 3 (IV7): arranque grave, empuje hacia el clímax y resolución media
        (-3, -2, 0, 2, 3, 5, 5, 5, 6, 5, 3, 2, 0, 0, 0, 0),
        # Frase 4 (I7): motivo blues en registro medio con respuesta descendente
        (0, 2, 3, 5, 3, 2, 0, 0, 4, 6, 5, 3, 2, 0, -1, -1),
        # Frase 5 (V7-IV7): clímax del solo en registro medio-agudo bajando hacia el IV7
        (3, 5, 6, 7, 6, 5, 3, 3, 4, 3, 2, 0, -1, -2, -2, -2),
        # Frase 6 (turnaround): fraseo conclusivo hacia la tónica
        (2, 3, 2, 0, -1, -2, -2, -2, 2, 0, -1, -2, -4, -4, -4, -4),
    )

    # Plantillas rítmicas sincopadas por frase: (pasos_silencio, pasos_hold_sincopado)
    _RHYTHM_TEMPLATES: tuple[tuple[tuple[int, ...], tuple[int, ...]], ...] = (
        ((0, 6, 7), (2, 10, 14, 15)),
        ((4, 5, 11), (2, 8, 13, 14, 15)),
        ((0, 7, 12), (2, 6, 10, 14, 15)),
        ((5, 6), (2, 8, 12, 14, 15)),
        ((0, 8, 12), (3, 6, 10, 14, 15)),
        ((4, 7), (2, 6, 11, 13, 14, 15)),
    )

    def __init__(self) -> None:
        """
        Inicializa el perfil expresivo.
        """
        super().__init__(style_name="expressive")

    def get_action_pitches(self, spec: PhraseSpec) -> list[int]:
        """
        Obtiene las notas MIDI de la escala de blues del agente expresivo.

        Restringe el repertorio a la escala de blues para evitar choques con notas
        de acordes adyacentes en frases con cambio armónico.

        Args:
            spec: Especificación de la frase actual.

        Returns:
            Lista ordenada ascendentemente de números MIDI utilizables como acción.
        """
        # Se utilizan únicamente los grados de la escala de blues en el rango permitido
        blues_pcs = frozenset(
            get_agent_scale_pcs(self.style_name, spec.tonic, spec.mode)
        )
        return pitches_in_range(blues_pcs, spec.min_pitch, spec.max_pitch)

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
        is_cadence = step >= spec.num_steps - 3
        is_final_phrase = spec.phrase_id == 5

        # Grados clave relativos al acorde actual (tónica, 4ª, b5/tritono, 5ª y b7)
        root_pc = chord.root_pc
        fourth_pc = (chord.root_pc + 5) % 12
        tritone_pc = (chord.root_pc + 6) % 12
        fifth_pc = (chord.root_pc + 7) % 12
        flat7_pc = (chord.root_pc + 10) % 12

        # Selecciona la plantilla rítmica sincopada correspondiente a la frase actual
        rest_steps, hold_steps = self._RHYTHM_TEMPLATES[
            spec.phrase_id % len(self._RHYTHM_TEMPLATES)
        ]

        # Caso 1: Silencio expresivo (None) -> respiración fraseada variada por frase
        if action is None:
            if step in rest_steps:
                return 3.5
            return -1.4

        # Caso 2: Sostener nota activa ('HOLD') -> síncopas ligadas y cierre conclusivo
        if action == "HOLD":
            if not is_sounding or last_pitch is None:
                return -1.6
            if step in rest_steps:
                return (
                    -0.6
                )  # Permite que el silencio de fraseo gane en los pasos de aire

            last_pc = last_pitch % 12

            # Evita sostener un tritono (b5) como nota larga, ya que suena disonante
            if last_pc == tritone_pc and not is_chord_tone(last_pitch, chord):
                return -1.8

            # En el tramo final se exige resolución firme en tónica o quinta
            if is_cadence and step in hold_steps:
                if last_pc == root_pc:
                    return 4.6 if is_final_phrase else 4.3
                if last_pc == fifth_pc:
                    return 3.1 if is_final_phrase else 3.8
                if last_pc == flat7_pc:
                    return 1.4
                return 1.8 if is_chord_tone(last_pitch, chord) else -0.8

            # Se favorecen las notas del acorde y las blue notes en los puntos de ligadura
            if step in hold_steps:
                if is_chord_tone(last_pitch, chord):
                    return 3.6
                if is_blue_note(last_pitch, spec.blue_note_pcs):
                    return 3.3
                return 2.6
            return 0.2

        # Caso 3: Ataque de nueva nota MIDI (int)
        pitch = action
        reward = 0.0

        pc = pitch % 12
        in_chord = is_chord_tone(pitch, chord)
        is_blue = is_blue_note(pitch, spec.blue_note_pcs)

        # Blue notes: muy expresivas en contratiempo, evitando apoyar la b5 en tiempos fuertes o cierre
        if is_blue:
            if pc == tritone_pc and (is_strong or is_cadence):
                reward -= 1.2
            else:
                reward += 1.25 if not is_on_beat else 0.35

        if in_chord:
            reward += 0.95 if is_strong else 0.45

        # Resolución cadencial limpia en los últimos pasos (tónica o quinta)
        if is_cadence:
            if pc == root_pc:
                reward += 2.6 if is_final_phrase else 2.0
            elif pc == fifth_pc:
                reward += 0.8 if is_final_phrase else 1.3
            elif pc == flat7_pc:
                reward -= 0.7
            elif not in_chord:
                reward -= 1.4

        # Síncopa: se favorecen los ataques fuera del pulso principal
        if not is_on_beat:
            reward += 1.10
        else:
            reward -= 0.20

        # Movimiento melódico idiomático de blues:
        # 1) Si la nota previa fue el tritono (b5), se exige resolución por semitono a 5ª o 4ª
        if last_pitch is not None:
            diff = abs(pitch - last_pitch)
            last_was_tritone = (last_pitch % 12) == tritone_pc

            if last_was_tritone:
                if diff == 1 and pc in (fifth_pc, fourth_pc):
                    reward += (
                        2.10  # Resolución clásica de blue note (b5 -> 5 ó b5 -> 4)
                    )
                else:
                    reward -= 1.60  # Evita saltos disonantes desde la b5
            else:
                # 2) Giros pentatónicos naturales (tonos, terceras menores y cuartas justas)
                if diff in (2, 3):
                    reward += 1.45
                elif diff == 5:
                    reward += 1.05
                elif diff == 1:
                    # El semitono se reserva a entradas hacia la b5
                    reward += 0.95 if pc == tritone_pc else 0.25
                elif diff == 4:
                    reward += 0.85
                elif diff == 7:
                    reward += 0.30
                elif diff == 6:
                    reward -= 1.10  # Se penaliza el salto de tritono
                elif diff == 0:
                    reward -= 0.65  # Permite repetición puntual sin caer en bucles
                else:
                    reward -= 1.60

        # Contorno direccional suave; se relaja en la cadencia para no desviar la nota final
        mid_pitch = (spec.min_pitch + spec.max_pitch) // 2
        contour = self._CONTOUR_PATTERNS[spec.phrase_id % len(self._CONTOUR_PATTERNS)]
        target_pitch = mid_pitch + contour[step % len(contour)]
        contour_weight = 0.06 if is_cadence else 0.26
        reward -= contour_weight * abs(pitch - target_pitch)

        return reward

    def articulation_for(
        self,
        step: int,
        pitch: int,
        spec: PhraseSpec,
    ) -> Articulation:
        """
        Asigna bend a blue notes y 3ª menor sobre acorde dominante, y vibrato
        en notas de reposo.

        Args:
            step: Paso de inicio de la nota dentro de la frase.
            pitch: Número MIDI de la nota.
            spec: Especificación de la frase actual.

        Returns:
            'bend' si es una blue note, 'vibrato' en el cierre, o 'normal'.
        """
        chord = spec.chords_by_step[step]
        minor_third_pc = (chord.root_pc + 3) % 12
        is_minor_third_clash = (pitch % 12) == minor_third_pc and (
            (chord.root_pc + 4) % 12 in chord.pitch_classes
        )

        # Bend en blue notes y en la 3ª menor "arrastrada" sobre acorde mayor (sonido blues clásico)
        if is_blue_note(pitch, spec.blue_note_pcs) or is_minor_third_clash:
            return "bend"

        # Vibrato en el cierre de frase y en los puntos de apoyo largos del compás
        if step >= spec.num_steps - 4 or step in (1, 5, 9):
            return "vibrato"

        return "normal"

    def velocity_for(self, step: int, pitch: int, spec: PhraseSpec) -> int:
        """
        Aplica un arco dinámico más amplio en el estilo expresivo (de fraseo íntimo a clímax).

        Args:
            step: Paso de inicio de la nota dentro de la frase.
            pitch: Número MIDI de la nota.
            spec: Especificación de la frase actual.

        Returns:
            Intensidad MIDI acentuada en síncopas y blue notes.
        """
        # Crecimiento marcado desde la frase 1 hasta el clímax en la frase 5
        phrase_arc = (-12, -4, +6, +14, +22, 0)
        base = 80 + phrase_arc[spec.phrase_id % len(phrase_arc)]

        if is_blue_note(pitch, spec.blue_note_pcs):
            vel = base + 18
        elif not BluesEnvironment.is_on_beat(step):
            vel = base + 10  # Acento sincopado fuerte
        else:
            vel = (
                base - 8
            )  # Notas a tiempo más recogidas para dar empuje al contratiempo

        return max(48, min(127, vel))
