# src/music/theory.py
from __future__ import annotations

from src.music.models import Chord

# Nombres de las doce notas musicales, en cifrado americano
NOTE_NAMES = (
    "C",
    "Db",
    "D",
    "Eb",
    "E",
    "F",
    "Gb",
    "G",
    "Ab",
    "A",
    "Bb",
    "B",
)

# Relación entre nota y clase de altura (pitch class)
# Se tienen en cuenta las enarmonías, notas con distinto nombre e igual sonido (ej. "C#" y "Db")
NAME_TO_PC = {name: i for i, name in enumerate(NOTE_NAMES)}
NAME_TO_PC.update({"C#": 1, "D#": 3, "F#": 6, "G#": 8, "A#": 10})

# Intervalos, en semitonos, respecto a la tónica (nota raíz que da nombre al acorde)
CHORD_INTERVALS: dict[str, tuple[int, ...]] = {
    "dom7": (0, 4, 7, 10),  # 1, 3, 5, b7 (ej. C7 = C, E, G, Bb)
    "min7": (0, 3, 7, 10),  # 1, b3, 5, b7 (ej. Am7 = A, C, E, G)
}

# Intervalos de las escalas que pueden utilizar los agentes melódicos
SCALE_INTERVALS: dict[str, tuple[int, ...]] = {
    "major_pentatonic": (0, 2, 4, 7, 9),  # 1, 2, 3, 5, 6
    "minor_pentatonic": (0, 3, 5, 7, 10),  # 1, b3, 4, 5, b7
    "blues_minor": (0, 3, 5, 6, 7, 10),  # 1, b3, 4, b5, 5, b7
    "blues_major": (0, 2, 3, 4, 7, 9),  # 1, 2, b3, 3, 5, 6
    "mixolydian": (0, 2, 4, 5, 7, 9, 10),  # 1, 2, 3, 4, 5, 6, b7
    "dorian": (0, 2, 3, 5, 7, 9, 10),  # 1, 2, b3, 4, 5, 6, b7
    "dorian_blues": (0, 2, 3, 5, 6, 7, 9, 10),  # Dórica + b5 (sobre blues menor)
    "blues_hybrid": (
        0,
        2,
        3,
        4,
        5,
        6,
        7,
        9,
        10,
    ),  # Mixo + blues (sobre blues mayor)
}

# Escala preferida por perfil de agente según el modo de la progresión
AGENT_PREFERRED_SCALES: dict[str, dict[str, str]] = {
    "formal": {
        "major_blues": "mixolydian",
        "minor_blues": "dorian",
    },
    "expressive": {
        "major_blues": "blues_minor",
        "minor_blues": "blues_minor",
    },
}

# Intervalos de las tres blue notes respecto a la tónica (b3, b5, b7)
BLUE_NOTE_INTERVALS = (3, 6, 10)

# Progresiones armónicas disponibles
# Se define la tonalidad, modo, escala de referencia y los acordes de cada compás
PROGRESSIONS: dict[str, dict] = {
    "blues_C_standard": {
        "tonic": "C",
        "mode": "major_blues",
        "scale_type": "blues_hybrid",
        "bars": [
            "C7",
            "C7",
            "C7",
            "C7",
            "F7",
            "F7",
            "C7",
            "C7",
            "G7",
            "F7",
            "C7",
            "C7",
        ],
    },
    "blues_C_turnaround": {
        "tonic": "C",
        "mode": "major_blues",
        "scale_type": "blues_hybrid",
        "bars": [
            "C7",
            "F7",
            "C7",
            "C7",
            "F7",
            "F7",
            "C7",
            "C7",
            "G7",
            "F7",
            "C7",
            "G7",
        ],
    },
    "blues_A_minor": {
        "tonic": "A",
        "mode": "minor_blues",
        "scale_type": "dorian_blues",
        "bars": [
            "Am7",
            "Am7",
            "Am7",
            "Am7",
            "Dm7",
            "Dm7",
            "Am7",
            "Am7",
            "E7",
            "Dm7",
            "Am7",
            "E7",
        ],
    },
}


def midi_to_name(pitch: int | None) -> str:
    """
    Convierte una nota MIDI en su nombre musical y su octava.

    Args:
        pitch: Número MIDI de la nota que se quiere convertir.
            Si vale None, se interpreta como un silencio.

    Returns:
        Nombre de la nota con su octava (por ejemplo, 'C4')
        o 'REST' si se trata de un silencio.
    """
    if pitch is None:
        return "REST"

    # Calcula la octava y obtiene el nombre de la nota dentro de ella
    octave = (pitch // 12) - 1
    return f"{NOTE_NAMES[pitch % 12]}{octave}"


def build_chord(name: str, base_octave: int = 3) -> Chord:
    """
    Construye un acorde a partir de su nombre, como C7, F7 o Am7.

    Identifica su tipo y fundamental, calcula las notas que lo forman
    y genera las correspondientes notas MIDI para el acompañamiento.

    Args:
        name: Nombre del acorde. Actualmente se admiten acordes
            dominantes de séptima ('7') y menores de séptima ('m7').
        base_octave: Octava en la que se sitúa la fundamental
            del acorde para construir el acompañamiento. Por defecto, 3.

    Returns:
        Objeto Chord con la información del acorde y sus notas MIDI.

    Raises:
        ValueError: Si el acorde tiene un formato no admitido
            o su fundamental no está registrada.
    """
    # Identifica el tipo de acorde a partir de su terminación
    if name.endswith("m7"):  # Menor
        root_name = name[:-2]
        quality = "min7"
    elif name.endswith("7"):  # Dominante
        root_name = name[:-1]
        quality = "dom7"
    else:
        raise ValueError(f"Formato de acorde no soportado: {name}")

    # Comprueba que la nota fundamental esté registrada
    if root_name not in NAME_TO_PC:
        raise ValueError(f"Fundamental desconocida en el acorde: {name}")

    root_pc = NAME_TO_PC[root_name]

    # Obtiene los intervalos del acorde y calcula sus notas, independientemente de la octava en la que se encuentren
    intervals = CHORD_INTERVALS[quality]
    pcs = frozenset((root_pc + iv) % 12 for iv in intervals)

    # Convierte la fundamental a MIDI y añade los intervalos para obtener las notas concretas del acompañamiento
    root_midi = (base_octave + 1) * 12 + root_pc
    voicing = tuple(root_midi + iv for iv in intervals)

    return Chord(
        name=name,
        root_pc=root_pc,
        quality=quality,
        pitch_classes=pcs,
        voicing_midi=voicing,
    )


def get_scale_pcs(tonic: str, scale_type: str = "blues_hybrid") -> frozenset[int]:
    """
    Obtiene las notas de una escala a partir de su tónica y su tipo.

    Args:
        tonic: Nota sobre la que se construye la escala.
        scale_type: Nombre de la escala definida en SCALE_INTERVALS.
            Por defecto se utiliza 'blues_hybrid'.

    Returns:
        Conjunto de clases de altura (0..11) que forman la escala.

    Raises:
        ValueError: Si la tónica o el tipo de escala no están registrados.
    """
    if tonic not in NAME_TO_PC:
        raise ValueError(f"Tónica desconocida: {tonic}")
    if scale_type not in SCALE_INTERVALS:
        raise ValueError(f"Tipo de escala desconocido: {scale_type}")

    # Obtiene la clase de altura de la tónica y suma los intervalos
    # de la escala para calcular todas sus notas
    tonic_pc = NAME_TO_PC[tonic]
    return frozenset((tonic_pc + iv) % 12 for iv in SCALE_INTERVALS[scale_type])


def get_agent_scale_pcs(agent_style: str, tonic: str, mode: str) -> frozenset[int]:
    """
    Obtiene la escala que corresponde a un agente según su perfil
    y el modo de la progresión.

    Args:
        agent_style: Perfil musical del agente ('formal' o 'expressive').
        tonic: Nota fundamental de la tonalidad.
        mode: Tipo de blues ('major_blues' o 'minor_blues').

    Returns:
        Conjunto de clases de altura de la escala seleccionada.

    Raises:
        ValueError: Si el perfil del agente, el modo o la tónica
            no están registrados.
    """
    if agent_style not in AGENT_PREFERRED_SCALES:
        raise ValueError(f"Estilo de agente desconocido: {agent_style}")
    if mode not in AGENT_PREFERRED_SCALES[agent_style]:
        raise ValueError(f"Modo desconocido para '{agent_style}': {mode}")

    # Selecciona la escala asignada al perfil y al modo de la progresión
    scale_type = AGENT_PREFERRED_SCALES[agent_style][mode]

    # Obtiene las notas de esa escala en la tonalidad indicada
    return get_scale_pcs(tonic, scale_type)


def get_blue_note_pcs(tonic: str) -> frozenset[int]:
    """
    Obtiene las tres blue notes correspondientes a una tonalidad.

    Args:
        tonic: Nota fundamental de la tonalidad.

    Returns:
        Conjunto de clases de altura de las blue notes (b3, b5 y b7).

    Raises:
        ValueError: Si la tónica no está registrada.
    """
    if tonic not in NAME_TO_PC:
        raise ValueError(f"Tónica desconocida: {tonic}")

    # Calcula las blue notes sumando sus intervalos a la tónica
    tonic_pc = NAME_TO_PC[tonic]
    return frozenset((tonic_pc + iv) % 12 for iv in BLUE_NOTE_INTERVALS)


def pitches_in_range(
    allowed_pcs: frozenset[int],
    min_pitch: int = 60,
    max_pitch: int = 84,
) -> list[int]:
    """
    Devuelve las notas MIDI que pertenecen a un conjunto de clases
    de altura y se encuentran dentro de un rango determinado.

    Args:
        allowed_pcs: Clases de altura permitidas (0..11).
        min_pitch: Nota MIDI más grave que se puede utilizar.
        max_pitch: Nota MIDI más aguda que se puede utilizar.

    Returns:
        Lista ordenada de notas MIDI que cumplen ambas condiciones.

    Raises:
        ValueError: Si la nota mínima es mayor que la máxima.
    """
    if min_pitch > max_pitch:
        raise ValueError(
            f"Rango MIDI inválido: min_pitch ({min_pitch}) > max_pitch ({max_pitch})"
        )

    # Conserva las notas cuyas pitch classes están entre las permitidas, dentro del rango MIDI
    return [p for p in range(min_pitch, max_pitch + 1) if (p % 12) in allowed_pcs]


def is_chord_tone(pitch: int | None, chord: Chord) -> bool:
    """
    Comprueba si una nota pertenece a un acorde determinado.

    Args:
        pitch: Número MIDI de la nota. Si vale None, representa un silencio.
        chord: Acorde con el que se quiere comparar la nota.

    Returns:
        True si la nota pertenece al acorde; False si no pertenece
        o si se trata de un silencio.
    """
    # Compara la clase de altura de la nota con las del acorde
    return pitch is not None and (pitch % 12) in chord.pitch_classes


def is_scale_tone(pitch: int | None, scale_pcs: frozenset[int]) -> bool:
    """
    Comprueba si una nota pertenece a una escala determinada.

    Args:
        pitch: Número MIDI de la nota. Si vale None, representa un silencio.
        scale_pcs: Clases de altura que forman la escala.

    Returns:
        True si la nota pertenece a la escala; False en caso contrario.
    """
    # Comprueba si la clase de altura de la nota se encuentra en la escala
    return pitch is not None and (pitch % 12) in scale_pcs


def is_blue_note(pitch: int | None, blue_note_pcs: frozenset[int]) -> bool:
    """
    Comprueba si una nota corresponde a una de las blue notes
    de la tonalidad.

    Args:
        pitch: Número MIDI de la nota. Si vale None, representa un silencio.
        blue_note_pcs: Clases de altura correspondientes a las blue notes.

    Returns:
        True si la nota es una blue note; False en caso contrario.
    """
    # Comprueba si la clase de altura de la nota está entre las blue notes
    return pitch is not None and (pitch % 12) in blue_note_pcs
