# src/main.py
from __future__ import annotations

import argparse
from pathlib import Path

from src.agents.baselines import RandomAgent, ReactiveFormalAgent
from src.agents.critic import CriticAgent
from src.music.environment import BluesEnvironment
from src.music.midi_export import export_solo_to_midi
from src.music.models import Phrase
from src.music.theory import PROGRESSIONS
from src.music.visualizer import plot_piano_roll


def run_single_agent(
    mode: str,
    progression: str,
    seed: int,
    output_dir: Path,
    bpm: int,
) -> None:
    """
    Ejecuta un agente individual sobre un blues de 12 compases y exporta MIDI,
    PNG y métricas.

    Args:
        mode: Modo de ejecución ('random' o 'reactive').
        progression: Nombre de la progresión registrada en PROGRESSIONS.
        seed: Semilla aleatoria para reproducibilidad.
        output_dir: Carpeta donde guardar el archivo MIDI y el Piano Roll.
        bpm: Tempo de exportación MIDI en negras por minuto.

    Raises:
        ValueError: Si el modo solicitado no está soportado.
    """
    env = BluesEnvironment(progression_name=progression)
    critic = CriticAgent()

    # Selección de agente según el modo de ejecución
    if mode == "random":
        agent = RandomAgent(seed=seed)
    elif mode == "reactive":
        agent = ReactiveFormalAgent(seed=seed)
    else:
        raise ValueError(f"Modo desconocido en Fase 1: {mode}")

    phrases: list[Phrase] = []
    prev_pitch: int | None = None
    all_metrics: list[dict[str, float]] = []

    print(f"=== ColTrain | modo={mode} | progresión={progression} | seed={seed} ===")

    # Genera y evalúa cada frase del solo utilizando el agente crítico
    for phrase_id in range(env.num_phrases):
        spec = env.get_phrase_spec(phrase_id=phrase_id, prev_pitch=prev_pitch)
        phrase = agent.generate_phrase(spec)

        valid, errors = critic.check_hard_constraints(phrase, spec)
        metrics = critic.evaluate(phrase, spec)

        all_metrics.append(metrics)
        phrases.append(phrase)

        # Conserva la última nota para dar continuidad entre frases
        if phrase.sounded_events:
            prev_pitch = phrase.sounded_events[-1].pitch

        status = "OK" if valid else f"FAIL ({errors})"
        print(
            f"Frase {phrase_id + 1}/6 [{phrase.author_id}] -> {status} | "
            f"Arm={metrics['harmony']:.2f} Coh={metrics['coherence']:.2f} "
            f"Var={metrics['variety']:.2f} Exp={metrics['expressivity']:.2f}"
        )

    # Media de las métricas de todas las frases
    avg = {
        k: sum(m[k] for m in all_metrics) / len(all_metrics)
        for k in all_metrics[0]
    }
    print(
        f"Media global -> Arm={avg['harmony']:.3f} | Coh={avg['coherence']:.3f} | "
        f"Var={avg['variety']:.3f} | Exp={avg['expressivity']:.3f}"
    )

    # Exporta a MIDI
    midi_path = export_solo_to_midi(
        env=env,
        phrases=phrases,
        output_path=output_dir / f"solo_{mode}_{progression}_s{seed}.mid",
        bpm=bpm,
    )

    # Genera la representación gráfica de las notas mediante un Piano Roll
    png_path = plot_piano_roll(
        env=env,
        phrases=phrases,
        output_path=output_dir / f"piano_roll_{mode}_{progression}_s{seed}.png",
        title=f"ColTrain ({mode}) — {progression} (seed={seed})",
    )
    print(f"MIDI guardado en: {midi_path}")
    print(f"Piano Roll guardado en: {png_path}")


def parse_args() -> argparse.Namespace:
    """
    Parsea los argumentos de línea de comandos para ejecutar ColTrain.

    Returns:
        Objeto Namespace con los parámetros de configuración.
    """
    parser = argparse.ArgumentParser(description="ColTrain — Generador de solos de blues")

    parser.add_argument(
        "--mode",
        choices=["random", "reactive"],
        default="reactive",
        help="Modo de generación a ejecutar.",
    )

    parser.add_argument(
        "--progression",
        choices=list(PROGRESSIONS.keys()),
        default="blues_C_standard",
        help="Progresión de blues de 12 compases.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Semilla aleatoria.")
    parser.add_argument("--bpm", type=int, default=110, help="Tempo MIDI en BPM.")
    parser.add_argument("--output-dir", type=Path, default=Path("output"), help="Carpeta de salida.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_single_agent(
        mode=args.mode,
        progression=args.progression,
        seed=args.seed,
        output_dir=args.output_dir,
        bpm=args.bpm,
    )