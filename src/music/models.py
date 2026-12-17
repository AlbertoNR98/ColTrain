# src/music/models.py
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Articulation = Literal["normal", "bend", "vibrato"]


@dataclass(frozen=True)
class Chord:
    """
    Representa un acorde en un punto concreto de la progresión armónica.

    Attributes:
        name: Nombre del acorde (por ejemplo, 'C7', 'F7', 'Am7').
        root_pc: Nota fundamental del acorde, representada mediante su *pitch class*
            (del 0 al 11; C=0, C#=1, ..., B=11).
        quality: Cualidad armónica del acorde, dominante ('dom7') o séptima ('min7').
        pitch_classes: Notas que forman el acorde, sin tener en cuenta la octava en
            la que se encuentran.
        voicing_midi: Notas MIDI concretas que se utilizarán para
            reproducir el acorde en la pista de acompañamiento.
    """

    name: str
    root_pc: int
    quality: str
    pitch_classes: frozenset[int]
    voicing_midi: tuple[int, ...]


@dataclass(frozen=True)
class NoteEvent:
    """
    Representa una nota musical o un silencio dentro de una frase.
    El tiempo se mide mediante pasos de corchea.

    Attributes:
        pitch: Nota que se va a reproducir, expresada mediante su
            número MIDI (normalmente entre 48 y 84). Si vale None,
            el evento representa un silencio.
        start_step: Posición en la que comienza el evento,
            medida en corcheas.
        duration_steps: Duración del evento, también medida en
            corcheas (al menos un paso).
        velocity: Intensidad con la que se reproduce la nota,
            en un rango de 0 a 127.
        articulation: Forma de interpretar la nota: normal, bend
            o vibrato.
    """

    pitch: int | None
    start_step: int
    duration_steps: int
    velocity: int = 85
    articulation: Articulation = "normal"

    @property
    def end_step(self) -> int:
        """
        Devuelve la posición en la que termina el evento,
        calculada a partir de su inicio y duración.

        Returns:
            Paso temporal en el que termina el evento.
        """
        return self.start_step + self.duration_steps

    @property
    def is_rest(self) -> bool:
        """
        Comprueba si el evento representa un silencio.

        Returns:
            True si no tiene ninguna nota asignada; False si contiene
            una nota musical.
        """
        return self.pitch is None


@dataclass(frozen=True)
class PhraseSpec:
    """
    Contiene la información y las condiciones que recibe un solista
    para generar una frase musical de 2 compases (16 corcheas).

    Incluye la armonía, la tonalidad y los límites que debe respetar
    el agente al construir su melodía.

    Attributes:
        phrase_id: Identificador de la frase dentro del blues (0..5).
        start_step: Posición en la que comienza la frase dentro de
            la composición completa, medida en corcheas (0..95).
        num_steps: Número de pasos que ocupa la frase (normalmente 16).
        chords_by_step: Acorde que suena en cada paso de la frase.
        tonic: Tonalidad principal de la composición, como C o A.
        mode: Tipo de blues utilizado: mayor ('major_blues')
            o menor ('minor_blues').
        scale_pcs: Notas que pertenecen a la escala de referencia,
            sin tener en cuenta la octava.
        blue_note_pcs: Notas características del blues (b3, b5 y b7),
            que aportan expresividad a la melodía.
        min_pitch: Nota MIDI más grave que puede utilizar el solista.
        max_pitch: Nota MIDI más aguda que puede utilizar el solista.
        prev_pitch: Última nota de la frase anterior, expresada en
            número MIDI. Vale None si no hay una frase anterior.
    """

    phrase_id: int
    start_step: int
    num_steps: int
    chords_by_step: tuple[Chord, ...]
    tonic: str
    mode: Literal["major_blues", "minor_blues"]
    scale_pcs: frozenset[int]
    blue_note_pcs: frozenset[int]
    min_pitch: int = 60
    max_pitch: int = 84
    prev_pitch: int | None = None


@dataclass
class Phrase:
    """
    Representa una frase melódica completa generada por un agente solista.

    Almacena las notas y silencios que forman la melodía, junto con
    la información del agente que la ha generado y la valoración
    que hace de su propia propuesta.

    Attributes:
        phrase_id: Identificador de la frase dentro del solo (0..5).
        events: Secuencia ordenada de notas y silencios que forman
            la frase musical.
        author_id: Identificador del agente solista que ha generado
            la frase.
        claimed_utility: Valoración de la calidad de la frase declarada
            por el propio agente durante el protocolo CNP.
        metadata: Diccionario para guardar información adicional
            sobre la frase, como métricas o datos de generación.
    """

    phrase_id: int
    events: list[NoteEvent]
    author_id: str
    claimed_utility: float = 0.0
    metadata: dict = field(default_factory=dict)

    @property
    def total_steps(self) -> int:
        """
        Calcula cuánto dura la frase sumando la duración de todos
        sus eventos, incluidos los silencios.

        Returns:
            Duración total de la frase medida en corcheas.
        """
        return sum(event.duration_steps for event in self.events)

    @property
    def sounded_events(self) -> list[NoteEvent]:
        """
        Devuelve únicamente los eventos que contienen una nota,
        dejando fuera los silencios.

        Returns:
            Lista de eventos musicales que producen sonido.
        """
        return [event for event in self.events if not event.is_rest]
