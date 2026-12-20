# src/music/midi_export.py
from __future__ import annotations

from pathlib import Path

import mido

from src.music.environment import BluesEnvironment
from src.music.models import Phrase


def _step_to_tick(step: int, ticks_per_beat: int, swing: float = 0.60) -> int:
    """
    Convierte una corchea a ticks MIDI aplicando swing ligero de blues."""
    beat_idx = step // 2
    base_tick = beat_idx * ticks_per_beat
    if step % 2 == 0:
        return base_tick
    return base_tick + int(round(ticks_per_beat * swing))


def _build_track_from_absolute_events(
    track_name: str,
    program: int,
    channel: int,
    abs_events: list[tuple[int, int, mido.Message]],
    bpm: int | None = None,
) -> mido.MidiTrack:
    """
    Crea una pista MIDI a partir de una lista de eventos musicales.

    Los eventos se reciben con su posición exacta dentro de la pieza,
    expresada en ticks. Antes de añadirlos a la pista, los ordenamos
    y convertimos sus posiciones absolutas en tiempos relativos,
    que es el formato que utiliza MIDI.

    Args:
        track_name: Nombre de la pista en los metadatos MIDI.
        program: Número de instrumento General MIDI (0..127).
        channel: Canal MIDI asignado a la pista (0..15).
        abs_events: Lista de tuplas (tick_absoluto, prioridad, mensaje_mido).
            Menor prioridad se ejecuta antes en el mismo tick (ej. note_off antes de note_on).
        bpm: Tempo en negras por minuto (solo necesario en la pista 0).

    Returns:
        Objeto mido.MidiTrack listo para añadirse a un MidiFile.
    """
    track = mido.MidiTrack()

    # Añade metadatos de la pista y tempo (si se proporciona)
    track.append(mido.MetaMessage("track_name", name=track_name, time=0))
    if bpm is not None:
        track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))

    # Agrega mensaje de cambio de programa (instrumento) al inicio de la pista
    track.append(
        mido.Message("program_change", program=program, channel=channel, time=0)
    )

    # Convierte los eventos absolutos en tiempos relativos y los añade a la pista
    sorted_events = sorted(abs_events, key=lambda item: (item[0], item[1]))
    last_tick = 0

    for tick, _, msg in sorted_events:
        delta = max(0, tick - last_tick)
        track.append(msg.copy(time=delta))
        last_tick = tick

    # Final de pista
    track.append(mido.MetaMessage("end_of_track", time=0))
    return track


def export_solo_to_midi(
    env: BluesEnvironment,
    phrases: list[Phrase],
    output_path: str | Path,
    bpm: int = 110,
    solo_program: int = 30,
    chords_program: int = 5,
    ticks_per_beat: int = 480,
) -> Path:
    """
    Exporta un solo de blues completo y su acompañamiento a un archivo MIDI.

    El archivo se organiza en dos pistas independientes: una para los
    acordes de acompañamiento y otra para la melodía del solista.

    Args:
        env: Entorno BluesEnvironment que define la progresión de acordes y la estructura temporal.
        phrases: Lista de frases generadas que componen el solo.
        output_path: Ruta de salida del archivo .mid.
        bpm: Tempo de reproducción en pulsaciones por minuto (negras/min).
        solo_program: Instrumento General MIDI para el solo (30 = Overdriven Guitar).
        chords_program: Instrumento General MIDI para acordes (5 = Electric Piano 1).
        ticks_per_beat: Resolución temporal MIDI (ticks por negra).

    Returns:
        Objeto Path apuntando al archivo .mid generado.

    Raises:
        ValueError: Si bpm <= 0 o la lista de frases está vacía.
    """
    # Validación de parámetros de entrada
    if bpm <= 0:
        raise ValueError(f"El tempo bpm debe ser positivo, recibido: {bpm}")
    if not phrases:
        raise ValueError("No se puede exportar MIDI sin frases.")

    # Configuración de la resolución temporal y conversión de pasos a ticks
    ticks_per_step = ticks_per_beat // 2  # 1 paso = 1 corchea

    # --- Pista 0: Acompañamiento armónico (1 acorde por compás) ---
    chord_events: list[tuple[int, int, mido.Message]] = []
    bar_ticks = env.steps_per_bar * ticks_per_step

    for bar_idx, chord in enumerate(env.bar_chords):
        # Calcula los ticks de inicio y fin del acorde dentro del compás
        start_tick = bar_idx * bar_ticks
        end_tick = start_tick + bar_ticks - 20  # Pequeña separación entre compases

        for pitch in chord.voicing_midi:
            # Activa la nota del acorde con prioridad 1 (para que note_off se ejecute antes de note_on en el mismo tick)
            chord_events.append(
                (
                    start_tick,
                    1,
                    mido.Message("note_on", note=pitch, velocity=58, channel=1),
                )
            )

            # Desactiva la nota del acorde con prioridad 0 (para que note_off se ejecute antes de note_on en el mismo tick)
            chord_events.append(
                (
                    end_tick,
                    0,
                    mido.Message("note_off", note=pitch, velocity=0, channel=1),
                )
            )

    # Construcción de la pista de acordes a partir de los eventos absolutos
    chords_track = _build_track_from_absolute_events(
        track_name="Blues Chords",
        program=chords_program,
        channel=1,
        abs_events=chord_events,
        bpm=bpm,
    )

    # --- Pista 1: Solo melódico ---
    # Recorre todas las frases y sus eventos para construir la lista de eventos absolutos del solo
    solo_events: list[tuple[int, int, mido.Message]] = []

    for phrase in sorted(phrases, key=lambda p: p.phrase_id):
        # Calcula el desplazamiento de ticks de la frase dentro del solo completo
        phrase_offset = phrase.phrase_id * env.steps_per_phrase

        # Recorre los eventos de la frase y los convierte en eventos absolutos para la pista del solo
        for ev in phrase.events:
            if ev.is_rest or ev.pitch is None:
                continue

            # Calcula los ticks de inicio y fin del evento, asegurando un mínimo de duración
            start_tick = (phrase_offset + ev.start_step) * ticks_per_step
            end_tick = (phrase_offset + ev.end_step) * ticks_per_step - 10
            end_tick = max(start_tick + 20, end_tick)
            dur_ticks = end_tick - start_tick

            # Asegura afinación limpia justo antes del ataque
            solo_events.append(
                (start_tick, 0, mido.Message("pitchwheel", pitch=0, channel=0))
            )

            # Bend blues audible: entra 1 semitono abajo (-4096) y sube en rampa suave
            if ev.articulation == "bend":
                bend_len = min(180, int(dur_ticks * 0.55))
                steps_bend = (
                    (0, -4096),
                    (bend_len // 4, -3000),
                    (bend_len // 2, -1600),
                    ((3 * bend_len) // 4, -500),
                    (bend_len, 0),
                )
                for dt, pw in steps_bend:
                    solo_events.append(
                        (
                            start_tick + dt,
                            2,
                            mido.Message("pitchwheel", pitch=pw, channel=0),
                        )
                    )

            # Vibrato real mediante oscilación suave de pitchwheel en notas sostenidas
            elif ev.articulation == "vibrato" and dur_ticks >= 220:
                vib_tick = start_tick + 110
                sign = 1
                while vib_tick < end_tick - 40:
                    solo_events.append(
                        (
                            vib_tick,
                            2,
                            mido.Message("pitchwheel", pitch=360 * sign, channel=0),
                        )
                    )
                    sign *= -1
                    vib_tick += 65
                solo_events.append(
                    (end_tick, 0, mido.Message("pitchwheel", pitch=0, channel=0))
                )

            # Añade los eventos de note_on y note_off para la nota del solo con la prioridad adecuada
            solo_events.append(
                (
                    start_tick,
                    1,
                    mido.Message(
                        "note_on", note=ev.pitch, velocity=ev.velocity, channel=0
                    ),
                )
            )
            solo_events.append(
                (
                    end_tick,
                    0,
                    mido.Message("note_off", note=ev.pitch, velocity=0, channel=0),
                )
            )

    # Construcción de la pista del solo a partir de los eventos absolutos
    solo_track = _build_track_from_absolute_events(
        track_name="ColTrain Solo",
        program=solo_program,
        channel=0,
        abs_events=solo_events,
    )

    # Crea un archivo MIDI tipo 1 (multitrack) y añade las pistas de acordes y solo
    midi = mido.MidiFile(type=1, ticks_per_beat=ticks_per_beat)
    midi.tracks.append(chords_track)
    midi.tracks.append(solo_track)

    # Guarda el archivo MIDI en la ruta especificada
    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    midi.save(str(dest))
    return dest
