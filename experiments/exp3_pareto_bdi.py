# experiments/exp3_pareto_bdi.py
from __future__ import annotations

import argparse
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from experiments.metrics import (
    METRIC_KEYS,
    aggregate_runs,
    evaluate_solo,
    save_summary_csv,
)
from src.agents.critic import CriticAgent
from src.agents.director import DEFAULT_DRAMATIC_ARC, DirectorBDI, DirectorDesires
from src.agents.profiles import ExpressiveProfile, FormalProfile
from src.agents.soloist import HybridSoloist
from src.music.environment import BluesEnvironment
from src.music.midi_export import export_solo_to_midi
from src.music.models import Phrase
from src.protocol.bus import MessageBus

# Asigna pesos iguales a las cuatro métricas en las seis frases
UNIFORM_ARC: tuple[dict[str, float], ...] = tuple(
    {"harmony": 0.25, "coherence": 0.25, "variety": 0.25, "expressivity": 0.25}
    for _ in range(6)
)


def _slugify(name: str) -> str:
    """
    Normaliza el nombre de una configuración para usarlo en rutas de archivo.

    Args:
        name: Nombre legible de la configuración (ej. 'VI (g=0.95)').

    Returns:
        Cadena en minúsculas sin espacios ni paréntesis (ej. 'vi_g095').
    """
    return (
        name.lower()
        .replace(" ", "_")
        .replace("(", "")
        .replace(")", "")
        .replace("=", "")
        .replace(".", "")
        .replace("-", "")
    )


def _run_single(env: BluesEnvironment, agent: HybridSoloist) -> list[Phrase]:
    """
    Genera un solo completo utilizando un único agente.

    Args:
        env: Entorno musical sobre el que se genera el solo.
        agent: Solista encargado de generar las frases.

    Returns:
        Lista de las seis frases generadas en orden.
    """
    phrases: list[Phrase] = []
    prev_pitch: int | None = None

    for phrase_id in range(env.num_phrases):
        spec = env.get_phrase_spec(phrase_id=phrase_id, prev_pitch=prev_pitch)
        phrase = agent.generate_phrase(spec)
        phrases.append(phrase)

        # Conserva la última nota para enlazar la siguiente frase
        if phrase.sounded_events:
            prev_pitch = phrase.sounded_events[-1].pitch

    return phrases


def _evaluate_arc_alignment(
    env: BluesEnvironment,
    phrases: list[Phrase],
    critic: CriticAgent,
) -> tuple[float, list[dict[str, float]]]:
    """
    Evalúa cuánto se ajusta el solo al arco dramático establecido.

    Args:
        env: Entorno musical BluesEnvironment.
        phrases: Frases que forman el solo.
        critic: Agente encargado de evaluar la calidad musical.

    Returns:
        Tupla con la puntuación media del arco y las métricas de cada frase.
    """
    prev_pitch: int | None = None
    per_phrase: list[dict[str, float]] = []
    arc_scores: list[float] = []

    for phrase in sorted(phrases, key=lambda p: p.phrase_id):
        spec = env.get_phrase_spec(phrase_id=phrase.phrase_id, prev_pitch=prev_pitch)
        m = critic.evaluate(phrase, spec)
        per_phrase.append(m)

        # Aplica a cada frase los pesos definidos para su posición en el solo
        weights = DEFAULT_DRAMATIC_ARC[phrase.phrase_id % len(DEFAULT_DRAMATIC_ARC)]
        arc_scores.append(sum(weights[k] * m[k] for k in METRIC_KEYS))

        if phrase.sounded_events:
            prev_pitch = phrase.sounded_events[-1].pitch

    return float(np.mean(arc_scores)), per_phrase


def _plot_pareto_2d(
    pareto_history: list[dict],
    chosen_metrics: list[tuple[str, dict[str, float]]],
    critic: CriticAgent,
    output_path: Path,
) -> Path:
    """
    Representa las ofertas y el Frente de Pareto según armonía y expresividad.

    Args:
        pareto_history: Historial de propuestas guardado por el DirectorBDI.
        chosen_metrics: Autor y métricas de las frases seleccionadas.
        critic: Agente utilizado para calcular el Frente de Pareto.
        output_path: Ruta donde se guardará la gráfica.

    Returns:
        Ruta del archivo PNG generado.
    """
    all_points: list[tuple[str, dict[str, float]]] = []

    for entry in pareto_history:
        for cand in entry["all_candidates"]:
            all_points.append((cand["sender"], cand["metrics"]))

    # Calcula la frontera considerando únicamente armonía y expresividad
    dummy_eval = [(sender, None, m) for sender, m in all_points]
    front_2d = critic.pareto_front(
        dummy_eval, keys=("harmony", "expressivity")
    )  # type: ignore[arg-type]
    front_sorted = sorted(front_2d, key=lambda item: item[2]["harmony"])

    fig, ax = plt.subplots(figsize=(8.5, 5.2), dpi=150)

    # Separa las propuestas según el perfil del solista que las ha generado
    formal_pts = [m for s, m in all_points if s == "formal_soloist"]
    expr_pts = [m for s, m in all_points if s == "expressive_soloist"]

    if formal_pts:
        ax.scatter(
            [m["harmony"] for m in formal_pts],
            [m["expressivity"] for m in formal_pts],
            color="#1f77b4",
            s=75,
            alpha=0.75,
            label="Ofertas Formal",
        )

    if expr_pts:
        ax.scatter(
            [m["harmony"] for m in expr_pts],
            [m["expressivity"] for m in expr_pts],
            color="#d62728",
            s=75,
            alpha=0.75,
            label="Ofertas Expresivo",
        )

    if front_sorted:
        fx = [item[2]["harmony"] for item in front_sorted]
        fy = [item[2]["expressivity"] for item in front_sorted]
        ax.plot(
            fx,
            fy,
            color="#2ca02c",
            linestyle="--",
            linewidth=2.0,
            label="Frente de Pareto 2D",
        )

    # Marca las frases que finalmente ha elegido el director
    if chosen_metrics:
        cx = [m["harmony"] for _, m in chosen_metrics]
        cy = [m["expressivity"] for _, m in chosen_metrics]
        ax.scatter(
            cx,
            cy,
            facecolors="none",
            edgecolors="#111111",
            s=190,
            linewidths=1.8,
            label="Seleccionadas por DirectorBDI",
            zorder=5,
        )

    ax.set_xlim(0.0, 1.08)
    ax.set_ylim(0.0, 1.08)
    ax.set_xlabel("Armonía")
    ax.set_ylabel("Expresividad")
    ax.set_title(
        "Experimento 3: Frente de Pareto 2D (Armonía vs. Expresividad)",
        fontweight="bold",
    )
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(loc="lower left", framealpha=0.92)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)

    return output_path


def _plot_dramatic_arc(
    bdi_per_phrase: list[dict[str, float]],
    bdi_authors: list[str],
    fixed_per_phrase: list[dict[str, float]],
    output_path: Path,
) -> Path:
    """
    Compara la evolución de armonía y expresividad entre ambos métodos.

    Args:
        bdi_per_phrase: Métricas de cada frase generada por DirectorBDI.
        bdi_authors: Autores de las frases seleccionadas por DirectorBDI.
        fixed_per_phrase: Métricas de las frases generadas con pesos fijos.
        output_path: Ruta donde se guardará la gráfica.

    Returns:
        Ruta del archivo PNG generado.
    """
    phrases_x = np.arange(1, len(bdi_per_phrase) + 1)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6), dpi=150, sharey=True)

    # Primer panel: resultados del DirectorBDI con arco dramático
    ax1.plot(
        phrases_x,
        [m["harmony"] for m in bdi_per_phrase],
        marker="o",
        linewidth=2.2,
        color="#1f77b4",
        label="Armonía",
    )
    ax1.plot(
        phrases_x,
        [m["expressivity"] for m in bdi_per_phrase],
        marker="s",
        linewidth=2.2,
        color="#d62728",
        label="Expresividad",
    )

    # Identifica al solista que ha ganado cada frase
    for idx, author in enumerate(bdi_authors):
        short = "F" if "formal" in author else "E"
        color = "#1f77b4" if short == "F" else "#d62728"
        ax1.annotate(
            short,
            (phrases_x[idx], 1.03),
            ha="center",
            fontsize=9.5,
            fontweight="bold",
            color=color,
        )

    ax1.set_title("DirectorBDI + Pareto (Arco dramático)", fontweight="bold")
    ax1.set_xlabel("Frase del blues (1..6)")
    ax1.set_ylabel("Puntuación [0, 1]")
    ax1.set_xticks(phrases_x)
    ax1.set_ylim(0.0, 1.13)
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend(loc="lower center", framealpha=0.92)

    # Segundo panel: resultados del CNP con pesos uniformes
    ax2.plot(
        phrases_x,
        [m["harmony"] for m in fixed_per_phrase],
        marker="o",
        linewidth=2.2,
        color="#1f77b4",
        label="Armonía",
    )
    ax2.plot(
        phrases_x,
        [m["expressivity"] for m in fixed_per_phrase],
        marker="s",
        linewidth=2.2,
        color="#d62728",
        label="Expresividad",
    )

    ax2.set_title("CNP con pesos fijos uniformes (0.25)", fontweight="bold")
    ax2.set_xlabel("Frase del blues (1..6)")
    ax2.set_xticks(phrases_x)
    ax2.grid(True, linestyle=":", alpha=0.5)
    ax2.legend(loc="lower center", framealpha=0.92)

    fig.suptitle(
        "Experimento 3: Evolución del arco dramático por frase (F=Formal, E=Expresivo)",
        fontweight="bold",
        fontsize=11.5,
    )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)

    return output_path


def run_experiment_3(
    seeds: int = 30,
    progression: str = "blues_C_standard",
    output_dir: Path = Path("output"),
    export_midi: bool = True,
) -> dict[str, dict[str, tuple[float, float]]]:
    """
    Ejecuta el experimento de Pareto y arco dramático.

    Compara solistas individuales, un CNP con pesos uniformes y un DirectorBDI
    que adapta los pesos según la posición de cada frase en el solo.

    Args:
        seeds: Número de semillas aleatorias por configuración.
        progression: Progresión de blues utilizada en las pruebas.
        output_dir: Carpeta donde se guardan los resultados.
        export_midi: Indica si se exportan los MIDIs de la primera semilla.

    Returns:
        Diccionario con las medias y desviaciones típicas de cada configuración.
    """
    env = BluesEnvironment(progression_name=progression)
    critic = CriticAgent()

    config_names = [
        "Formal_Only",
        "Expressive_Only",
        "Fixed_Weighted_CNP",
        "DirectorBDI_Pareto",
    ]

    aggregated: dict[str, dict[str, tuple[float, float]]] = {}
    csv_rows: list[dict[str, str | float]] = []

    # Guarda los resultados de la primera semilla para generar las gráficas
    sample_pareto_history: list[dict] = []
    sample_bdi_chosen: list[tuple[str, dict[str, float]]] = []
    sample_bdi_per_phrase: list[dict[str, float]] = []
    sample_bdi_authors: list[str] = []
    sample_fixed_per_phrase: list[dict[str, float]] = []

    print(
        f"=== Experimento 3: Frente de Pareto y Arco Dramático "
        f"(N={seeds} semillas) ==="
    )

    for name in config_names:
        runs: list[dict[str, float]] = []
        best_score = -1.0
        best_phrases = None
        best_seed = 0

        for seed in range(seeds):
            t0 = time.perf_counter()
            director: DirectorBDI | None = None

            if name == "Formal_Only":
                agent = HybridSoloist(
                    "formal_soloist",
                    FormalProfile(),
                    planner_type="vi",
                    gamma=0.95,
                    seed=seed,
                )
                phrases = _run_single(env, agent)

            elif name == "Expressive_Only":
                agent = HybridSoloist(
                    "expressive_soloist",
                    ExpressiveProfile(),
                    planner_type="vi",
                    gamma=0.95,
                    seed=seed + 1000,
                )
                phrases = _run_single(env, agent)

            elif name == "Fixed_Weighted_CNP":
                bus = MessageBus()
                director = DirectorBDI(
                    bus=bus,
                    critic=critic,
                    desires=DirectorDesires(dramatic_arc=UNIFORM_ARC),
                    use_pareto=False,
                    use_verification=True,
                )

                participants = [
                    HybridSoloist(
                        "formal_soloist",
                        FormalProfile(),
                        planner_type="vi",
                        gamma=0.95,
                        seed=seed,
                    ),
                    HybridSoloist(
                        "expressive_soloist",
                        ExpressiveProfile(),
                        planner_type="vi",
                        gamma=0.95,
                        seed=seed + 1000,
                    ),
                ]

                phrases = director.compose_solo(
                    env=env,
                    participants=participants,
                    num_candidates=2,
                )

            else:
                bus = MessageBus()
                director = DirectorBDI(
                    bus=bus,
                    critic=critic,
                    desires=DirectorDesires(dramatic_arc=DEFAULT_DRAMATIC_ARC),
                    use_pareto=True,
                    use_verification=True,
                )

                participants = [
                    HybridSoloist(
                        "formal_soloist",
                        FormalProfile(),
                        planner_type="vi",
                        gamma=0.95,
                        seed=seed,
                    ),
                    HybridSoloist(
                        "expressive_soloist",
                        ExpressiveProfile(),
                        planner_type="vi",
                        gamma=0.95,
                        seed=seed + 1000,
                    ),
                ]

                phrases = director.compose_solo(
                    env=env,
                    participants=participants,
                    num_candidates=2,
                )

            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            metrics = evaluate_solo(env, phrases, critic)
            arc_score, per_phrase = _evaluate_arc_alignment(env, phrases, critic)

            # Calcula cuántas frases gana cada perfil y cuántas veces cambia el autor
            authors = [p.author_id for p in sorted(phrases, key=lambda p: p.phrase_id)]
            transitions = sum(1 for a, b in zip(authors, authors[1:]) if a != b)

            metrics["arc_score"] = arc_score
            metrics["formal_wins"] = float(
                sum(1 for a in authors if a == "formal_soloist")
            )
            metrics["expressive_wins"] = float(
                sum(1 for a in authors if a == "expressive_soloist")
            )
            metrics["alternation_rate"] = transitions / max(1, len(authors) - 1)
            metrics["time_ms"] = elapsed_ms
            runs.append(metrics)

            if arc_score > best_score:
                best_score = arc_score
                best_phrases = phrases
                best_seed = seed

            if seed == 0:
                if name == "DirectorBDI_Pareto" and director is not None:
                    sample_pareto_history = director.beliefs.pareto_history
                    sample_bdi_per_phrase = per_phrase
                    sample_bdi_authors = authors
                    sample_bdi_chosen = list(zip(authors, per_phrase))

                elif name == "Fixed_Weighted_CNP":
                    sample_fixed_per_phrase = per_phrase

        # Exporta a MIDI los mejores resultados
        if export_midi and best_phrases is not None:
            export_solo_to_midi(
                env=env,
                phrases=best_phrases,
                output_path=output_dir
                / "exp3_midis"
                / f"exp3_{_slugify(name)}_best_s{best_seed}.mid",
            )

        # Agrupa los resultados de todas las semillas de esta configuración
        stats = aggregate_runs(runs)
        aggregated[name] = stats

        export_keys = (
            *METRIC_KEYS,
            "composite",
            "arc_score",
            "formal_wins",
            "expressive_wins",
            "alternation_rate",
            "time_ms",
        )

        row: dict[str, str | float] = {"config": name}
        for key in export_keys:
            mean_val, std_val = stats[key]
            row[f"{key}_mean"] = round(mean_val, 4)
            row[f"{key}_std"] = round(std_val, 4)

        csv_rows.append(row)

        print(
            f"{name:19s} | "
            f"Arco={stats['arc_score'][0]:.3f} | "
            f"Arm={stats['harmony'][0]:.3f} | Exp={stats['expressivity'][0]:.3f} | "
            f"F/E={stats['formal_wins'][0]:.1f}/{stats['expressive_wins'][0]:.1f} | "
            f"Alt={stats['alternation_rate'][0]:.2f}"
        )

    # Exporta el resumen y las dos gráficas del experimento
    csv_path = save_summary_csv(csv_rows, output_dir / "exp3_summary.csv")

    pareto_path = _plot_pareto_2d(
        sample_pareto_history,
        sample_bdi_chosen,
        critic,
        output_dir / "exp3_pareto_2d.png",
    )

    arc_path = _plot_dramatic_arc(
        sample_bdi_per_phrase,
        sample_bdi_authors,
        sample_fixed_per_phrase,
        output_dir / "exp3_dramatic_arc.png",
    )

    print(f"CSV guardado en: {csv_path}")
    print(f"Frente de Pareto 2D en: {pareto_path}")
    print(f"Evolución del arco dramático en: {arc_path}")

    return aggregated


def parse_args() -> argparse.Namespace:
    """
    Recoge los argumentos de ejecución del Experimento 3.
    """
    parser = argparse.ArgumentParser(
        description="Experimento 3: Frente de Pareto y Arco Dramático"
    )
    parser.add_argument(
        "--seeds",
        type=int,
        default=30,
        help="Número de semillas (por defecto 30).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Carpeta de salida.",
    )
    parser.add_argument(
        "--no-midi",
        action="store_true",
        help="Desactiva la exportación de archivos MIDI de muestra (seed=0).",
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    run_experiment_3(
        seeds=args.seeds,
        output_dir=args.output_dir,
        export_midi=not args.no_midi,
    )
