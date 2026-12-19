# src/music/environment.py
from __future__ import annotations

from src.music.models import Chord, PhraseSpec
from src.music.theory import (
    PROGRESSIONS,
    build_chord,
    get_blue_note_pcs,
    get_scale_pcs,
)


class BluesEnvironment:
    """
    Entorno musical discreto para una progresión de blues de 12 compases.

    Divide la pieza en 12 compases de 8 corcheas (96 pasos en total), agrupados
    en 6 frases de 2 compases (16 pasos por frase).

    Attributes:
        progression_name: Clave de la progresión seleccionada en PROGRESSIONS.
        tonic: Tonalidad principal de la pieza (por ejemplo, 'C' o 'A').
        mode: Modo de la progresión ('major_blues' o 'minor_blues').
        steps_per_bar: Número de corcheas por compás (8 en 4/4).
        bars_per_phrase: Número de compases por frase (2).
        num_bars: Número total de compases (12).
        num_phrases: Número total de frases (6).
        total_steps: Número total de corcheas de la pieza (96).
        min_pitch: Nota MIDI mínima (más grave) permitida para el solista.
        max_pitch: Nota MIDI máxima (más aguda) permitida para el solista.
        scale_pcs: Clases de altura válidas de la tonalidad global.
        blue_note_pcs: Clases de altura de las blue notes de la tonalidad.
        bar_chords: Lista con el objeto Chord asignado a cada uno de los 12 compases.
    """

    def __init__(
        self,
        progression_name: str = "blues_C_standard",
        min_pitch: int = 60,
        max_pitch: int = 84,
    ) -> None:
        """
        Inicializa el entorno musical con una progresión predefinida.

        Args:
            progression_name: Nombre de la progresión registrada en PROGRESSIONS.
            min_pitch: Límite inferior MIDI para el registro del solista.
            max_pitch: Límite superior MIDI para el registro del solista.

        Raises:
            ValueError: Si la progresión no existe o el rango MIDI es inválido.
        """
        # Validación de la progresión y los límites de altura
        if progression_name not in PROGRESSIONS:
            available = ", ".join(PROGRESSIONS.keys())
            raise ValueError(
                f"Progresión '{progression_name}' desconocida. Disponibles: {available}"
            )
        if min_pitch >= max_pitch:
            raise ValueError(
                f"Rango MIDI inválido: min_pitch ({min_pitch}) debe ser < max_pitch ({max_pitch})"
            )

        # Inicialización de atributos según la progresión seleccionada
        spec = PROGRESSIONS[progression_name]
        self.progression_name: str = progression_name
        self.tonic: str = spec["tonic"]
        self.mode: str = spec["mode"]

        # Configuración de la estructura temporal del blues
        self.steps_per_bar: int = 8
        self.bars_per_phrase: int = 2
        self.num_bars: int = len(spec["bars"])
        self.num_phrases: int = self.num_bars // self.bars_per_phrase
        self.steps_per_phrase: int = self.steps_per_bar * self.bars_per_phrase
        self.total_steps: int = self.num_bars * self.steps_per_bar

        # Configuración de los límites de altura para el solista
        self.min_pitch: int = min_pitch
        self.max_pitch: int = max_pitch

        # Configuración de las clases de altura válidas según la tonalidad y el modo
        self.scale_pcs: frozenset[int] = get_scale_pcs(self.tonic, spec["scale_type"])
        self.blue_note_pcs: frozenset[int] = get_blue_note_pcs(self.tonic)

        # Construcción de la lista de acordes por compás según la progresión
        self.bar_chords: list[Chord] = [build_chord(name) for name in spec["bars"]]

    def get_chord_at(self, step: int) -> Chord:
        """
        Devuelve el acorde activo en un paso global determinado.

        Args:
            step: Posición dentro del blues, medido en corcheas (0 <= step < total_steps).

        Returns:
            Objeto Chord correspondiente al compás que contiene ese paso.

        Raises:
            IndexError: Si step está fuera del rango [0, total_steps - 1].
        """
        if not (0 <= step < self.total_steps):
            raise IndexError(f"Paso {step} fuera de rango [0, {self.total_steps - 1}]")

        # Determina el índice del compás correspondiente al paso dado
        bar_idx = step // self.steps_per_bar
        return self.bar_chords[bar_idx]

    def get_phrase_spec(
        self,
        phrase_id: int,
        prev_pitch: int | None = None,
    ) -> PhraseSpec:
        """
        Construye la especificación completa de una frase de 2 compases.

        Args:
            phrase_id: Índice de la frase solicitada (0 <= phrase_id < num_phrases).
            prev_pitch: Última nota MIDI tocada en la frase anterior, o None si no hay.

        Returns:
            Instancia inmutable de PhraseSpec con los acordes y reglas de esa frase.

        Raises:
            IndexError: Si phrase_id está fuera de [0, num_phrases - 1].
        """
        if not (0 <= phrase_id < self.num_phrases):
            raise IndexError(
                f"phrase_id {phrase_id} fuera de rango [0, {self.num_phrases - 1}]"
            )

        # Calcula el paso inicial de la frase dentro del blues completo
        start_step = phrase_id * self.steps_per_phrase

        # Construye la tupla de acordes que suenan en cada paso de la frase
        chords = tuple(
            self.get_chord_at(start_step + offset)
            for offset in range(self.steps_per_phrase)
        )

        # Devuelve la especificación de la frase como un objeto inmutable
        return PhraseSpec(
            phrase_id=phrase_id,
            start_step=start_step,
            num_steps=self.steps_per_phrase,
            chords_by_step=chords,
            tonic=self.tonic,
            mode=self.mode,  # type: ignore[arg-type]
            scale_pcs=self.scale_pcs,
            blue_note_pcs=self.blue_note_pcs,
            min_pitch=self.min_pitch,
            max_pitch=self.max_pitch,
            prev_pitch=prev_pitch,
        )

    @staticmethod
    def is_strong_beat(step: int) -> bool:
        """
        Indica si un paso cae en un tiempo fuerte del compás (tiempos 1 y 3 en 4/4).

        Args:
            step: Paso temporal en corcheas (local o global).

        Returns:
            True si el paso corresponde al tiempo 1 (step % 8 == 0) o tiempo 3 (step % 8 == 4).
        """
        return (step % 4) == 0

    @staticmethod
    def is_on_beat(step: int) -> bool:
        """
        Comprueba si un paso cae sobre un pulso de negra (no a contratiempo/sincopado).

        Args:
            step: Paso temporal en corcheas (local o global).

        Returns:
            True si el paso es par (pulso de negra); False si es contratiempo (síncopa).
        """
        return (step % 2) == 0
