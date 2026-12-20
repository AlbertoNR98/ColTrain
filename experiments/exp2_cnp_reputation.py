# experiments/exp2_cnp_reputation.py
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
from src.agents.director import DirectorBDI
from src.agents.dishonest import DishonestSoloist
from src.agents.profiles import ExpressiveProfile, FormalProfile
from src.agents.soloist import HybridSoloist
from src.music.environment import BluesEnvironment
from src.music.midi_export import export_solo_to_midi
from src.protocol.bus import MessageBus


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


def _plot_reputation_impact(
    aggregated: dict[str, dict[str, tuple[float, float]]],
    output_path: Path,
) -> Path:
    """
    Genera una gráfica con la calidad musical y el comportamiento del agente deshonesto.

    Args:
        aggregated: Resultados agrupados por escenario y métrica, con media y desviación típica.
        output_path: Ruta donde se guardará la imagen.

    Returns:
        Ruta del archivo PNG generado.
    """
    configs = list(aggregated.keys())
    metrics_to_plot = [*METRIC_KEYS, "composite"]
    labels = ["Armonía", "Coherencia", "Variedad", "Expresividad", "Media global"]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13, 5.0), dpi=150, gridspec_kw={"width_ratios": [2.2, 1.0]}
    )

    # Panel izquierdo: comparación de las métricas musicales entre escenarios
    x = np.arange(len(metrics_to_plot))
    width = 0.25
    colors = ["#1f77b4", "#d62728", "#2ca02c"]

    for idx, cfg in enumerate(configs):
        means = [aggregated[cfg][m][0] for m in metrics_to_plot]
        stds = [aggregated[cfg][m][1] for m in metrics_to_plot]
        offset = (idx - 1) * width

        ax1.bar(
            x + offset,
            means,
            width,
            yerr=stds,
            capsize=3,
            label=cfg,
            color=colors[idx % len(colors)],
            alpha=0.9,
        )

    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=9.5)
    ax1.set_ylim(0.0, 1.12)
    ax1.set_ylabel("Puntuación normalizada [0, 1]")
    ax1.set_title("Calidad musical por escenario", fontweight="bold")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.legend(framealpha=0.92, fontsize=8.5, loc="upper right")

    # Panel derecho: victorias y reputación final del agente deshonesto
    dishonest_cfgs = [c for c in configs if "Dishonest" in c]
    x2 = np.arange(len(dishonest_cfgs))
    w2 = 0.34

    win_rates = [aggregated[c]["dishonest_win_rate"][0] for c in dishonest_cfgs]
    final_reps = [aggregated[c]["dishonest_final_rep"][0] for c in dishonest_cfgs]

    ax2.bar(
        x2 - w2 / 2,
        win_rates,
        w2,
        label="Tasa victorias deshonesto",
        color="#d62728",
        alpha=0.85,
    )
    ax2.bar(
        x2 + w2 / 2,
        final_reps,
        w2,
        label="Reputación final deshonesto",
        color="#ff7f0e",
        alpha=0.85,
    )

    ax2.set_xticks(x2)
    ax2.set_xticklabels(dishonest_cfgs, fontsize=8.5, rotation=10)
    ax2.set_ylim(0.0, 1.15)
    ax2.set_ylabel("Proporción / Reputación [0, 1]")
    ax2.set_title("Contención del fraude", fontweight="bold")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.legend(framealpha=0.92, fontsize=8.0, loc="upper right")

    fig.suptitle(
        "Experimento 2: Impacto de la verificación y reputación en Contract Net Protocol",
        fontweight="bold",
        fontsize=12,
    )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)

    return output_path


def run_experiment_2(
    seeds: int = 30,
    progression: str = "blues_C_standard",
    output_dir: Path = Path("output"),
    export_midi: bool = True,
) -> dict[str, dict[str, tuple[float, float]]]:
    """
    Ejecuta el Experimento 2 y guarda los resultados de cada escenario.

    Compara el comportamiento del sistema con solistas honestos y con un agente
    deshonesto, tanto con verificación como sin ella. También mide la calidad
    musical, las penalizaciones, las replanificaciones y el coste de ejecución.

    Args:
        seeds: Número de semillas utilizadas en cada escenario.
        progression: Progresión de blues utilizada en las pruebas.
        output_dir: Carpeta donde se guardan los resultados.
        export_midi: Si es True, exporta el solo correspondiente a seed=0.

    Returns:
        Diccionario con las medias y desviaciones típicas de cada escenario.
    """
    env = BluesEnvironment(progression_name=progression)
    critic = CriticAgent()

    # Los escenarios permiten comparar el efecto de introducir un agente deshonesto
    scenarios = {
        "Honest_BDI": {
            "with_dishonest": False,
            "use_verification": True,
            "use_pareto": True,
        },
        "Dishonest_NoVerif": {
            "with_dishonest": True,
            "use_verification": False,
            "use_pareto": False,
        },
        "Dishonest_WithVerif": {
            "with_dishonest": True,
            "use_verification": True,
            "use_pareto": True,
        },
    }

    aggregated: dict[str, dict[str, tuple[float, float]]] = {}
    csv_rows: list[dict[str, str | float]] = []

    print(f"=== Experimento 2: CNP, Verificación y Reputación (N={seeds} semillas) ===")

    for name, cfg in scenarios.items():
        runs: list[dict[str, float]] = []
        best_score = -1.0
        best_phrases = None
        best_seed = 0

        for seed in range(seeds):
            t0 = time.perf_counter()
            bus = MessageBus()

            # Se configura un Director distinto para cada ejecución
            director = DirectorBDI(
                bus=bus,
                critic=critic,
                use_pareto=cfg["use_pareto"],
                use_verification=cfg["use_verification"],
            )

            # Los dos solistas honestos utilizan perfiles musicales diferentes
            participants: list = [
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

            # Se añade el agente deshonesto únicamente en los escenarios correspondientes
            if cfg["with_dishonest"]:
                participants.append(
                    DishonestSoloist(
                        agent_id="dishonest_soloist",
                        inflated_claim=0.97,
                        bait_and_switch=True,
                        seed=seed + 2000,
                    )
                )

            phrases = director.compose_solo(
                env=env,
                participants=participants,
                num_candidates=2,
            )

            elapsed_ms = (time.perf_counter() - t0) * 1000.0

            # Se calculan las métricas musicales y los indicadores de comportamiento
            metrics = evaluate_solo(env, phrases, critic)

            if metrics["composite"] > best_score:
                best_score = metrics["composite"]
                best_phrases = phrases
                best_seed = seed

            dishonest_wins = director.beliefs.win_counts.get("dishonest_soloist", 0)
            metrics["dishonest_win_rate"] = dishonest_wins / env.num_phrases
            metrics["dishonest_final_rep"] = director.beliefs.reputation.get(
                "dishonest_soloist", 0.0
            )
            metrics["fraud_events"] = float(len(director.beliefs.fraud_events))
            metrics["replan_count"] = float(director.beliefs.replan_count)
            metrics["messages_count"] = float(len(bus.get_trace()))
            metrics["time_ms"] = elapsed_ms

            runs.append(metrics)

        # Exporta a MIDI los mejores resultados
        if export_midi and best_phrases is not None:
            export_solo_to_midi(
                env=env,
                phrases=best_phrases,
                output_path=output_dir
                / "exp2_midis"
                / f"exp2_{_slugify(name)}_best_s{best_seed}.mid",
            )

        # Se calculan las medias y desviaciones típicas de todas las ejecuciones
        stats = aggregate_runs(runs)
        aggregated[name] = stats

        # Métricas que se incluirán en el resumen CSV
        export_keys = (
            *METRIC_KEYS,
            "composite",
            "valid_rate",
            "dishonest_win_rate",
            "dishonest_final_rep",
            "fraud_events",
            "replan_count",
            "messages_count",
            "time_ms",
        )

        row: dict[str, str | float] = {"scenario": name}

        # Se guardan por separado la media y la desviación típica de cada métrica
        for key in export_keys:
            mean_val, std_val = stats[key]
            row[f"{key}_mean"] = round(mean_val, 4)
            row[f"{key}_std"] = round(std_val, 4)

        csv_rows.append(row)

        print(
            f"{name:20s} | "
            f"Comp={stats['composite'][0]:.3f}±{stats['composite'][1]:.3f} | "
            f"Arm={stats['harmony'][0]:.3f} | Exp={stats['expressivity'][0]:.3f} | "
            f"WinDesh={stats['dishonest_win_rate'][0]*100:5.1f}% | "
            f"RepDesh={stats['dishonest_final_rep'][0]:.2f} | "
            f"Fraudes={stats['fraud_events'][0]:.1f}"
        )

    # Se exportan el resumen estadístico y la gráfica comparativa
    csv_path = save_summary_csv(csv_rows, output_dir / "exp2_summary.csv")
    fig_path = _plot_reputation_impact(
        aggregated,
        output_dir / "exp2_reputation_impact.png",
    )

    print(f"CSV guardado en: {csv_path}")
    print(f"Gráfica guardada en: {fig_path}")

    return aggregated


def parse_args() -> argparse.Namespace:
    """
    Define y recoge los argumentos de ejecución del Experimento 2.
    """
    parser = argparse.ArgumentParser(
        description="Experimento 2: CNP, Verificación y Reputación"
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

    run_experiment_2(
        seeds=args.seeds,
        output_dir=args.output_dir,
        export_midi=not args.no_midi,
    )
