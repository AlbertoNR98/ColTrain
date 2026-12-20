# experiments/exp1_planning_vs_rl.py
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
from src.agents.base import BaseSoloist
from src.agents.baselines import RandomAgent, ReactiveFormalAgent
from src.agents.critic import CriticAgent
from src.agents.profiles import FormalProfile
from src.agents.soloist import HybridSoloist
from src.music.environment import BluesEnvironment
from src.music.midi_export import export_solo_to_midi
from src.music.models import Phrase
from src.planning.mdp import PhraseMDP
from src.planning.qlearning import QLearningPlanner


def _run_solo(env: BluesEnvironment, agent: BaseSoloist) -> list[Phrase]:
    """
    Ejecuta un agente individual a lo largo de las 6 frases del blues.

    Args:
        env: Entorno musical BluesEnvironment.
        agent: Agente solista que generará cada frase.

    Returns:
        Lista de 6 frases secuenciales con continuidad de nota previa.
    """
    phrases: list[Phrase] = []
    prev_pitch: int | None = None

    # Genera las frases secuencialmente para conservar la continuidad melódica
    for phrase_id in range(env.num_phrases):
        spec = env.get_phrase_spec(phrase_id=phrase_id, prev_pitch=prev_pitch)
        phrase = agent.generate_phrase(spec)
        phrases.append(phrase)

        # La última nota sonora de cada frase condiciona el comienzo de la siguiente
        if phrase.sounded_events:
            prev_pitch = phrase.sounded_events[-1].pitch

    return phrases


def _plot_comparison(
    aggregated: dict[str, dict[str, tuple[float, float]]],
    output_path: Path,
) -> Path:
    """
    Genera el gráfico de barras comparativo de métricas entre configuraciones.

    Args:
        aggregated: Resultados agregados {config: {métrica: (media, std)}}.
        output_path: Ruta del archivo PNG de salida.

    Returns:
        Objeto Path de la imagen generada.
    """
    configs = list(aggregated.keys())
    metrics_to_plot = [*METRIC_KEYS, "composite"]
    labels = ["Armonía", "Coherencia", "Variedad", "Expresividad", "Media global"]

    # Distribuye las métricas en el eje X y reserva un ancho para cada configuración
    x = np.arange(len(metrics_to_plot))
    width = 0.15

    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=150)

    # Representa la media de cada métrica y su desviación típica mediante barras de error
    for idx, cfg in enumerate(configs):
        means = [aggregated[cfg][m][0] for m in metrics_to_plot]
        stds = [aggregated[cfg][m][1] for m in metrics_to_plot]
        offset = (idx - (len(configs) - 1) / 2) * width
        ax.bar(x + offset, means, width, yerr=stds, capsize=3, label=cfg, alpha=0.9)

    # Configura los ejes, los límites y los elementos visuales del gráfico
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylim(0.0, 1.12)
    ax.set_ylabel("Puntuación normalizada [0, 1]")
    ax.set_title(
        "Experimento 1: Planificación (MDP Value Iteration) vs. Aprendizaje (Q-Learning)",
        fontweight="bold",
    )
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(framealpha=0.92, fontsize=8.5, ncol=3, loc="upper right")

    # Crea la carpeta de destino y exporta la figura sin mantenerla abierta en memoria
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)
    return output_path


def _plot_ql_convergence(
    env: BluesEnvironment,
    seeds: int,
    ql_episodes: int,
    output_path: Path,
) -> Path:
    """
    Grafica la curva de convergencia de Q-Learning frente a Value Iteration en la frase 0.

    Args:
        env: Entorno musical BluesEnvironment.
        seeds: Número de semillas para promediar la curva de aprendizaje.
        ql_episodes: Número de episodios de entrenamiento de Q-Learning.
        output_path: Ruta del archivo PNG de salida.

    Returns:
        Objeto Path de la imagen generada.
    """
    spec = env.get_phrase_spec(phrase_id=0)
    profile = FormalProfile()

    # Obtiene las recompensas de referencia de Value Iteration con dos factores de descuento
    vi_high = PhraseMDP(profile=profile, gamma=0.95).generate_candidates(
        spec, "vi_095", seed=0
    )[0]
    vi_low = PhraseMDP(profile=profile, gamma=0.10).generate_candidates(
        spec, "vi_010", seed=0
    )[0]
    vi_high_reward = float(vi_high.metadata["mdp_total_reward"])
    vi_low_reward = float(vi_low.metadata["mdp_total_reward"])

    # Entrena Q-Learning con distintas semillas para estudiar la variabilidad del aprendizaje
    all_curves: list[list[float]] = []
    for seed in range(seeds):
        planner = QLearningPlanner(profile=profile, gamma=0.95, episodes=ql_episodes)
        _, rewards, _ = planner.train(spec, seed=seed)
        all_curves.append(rewards)

    # Calcula la recompensa media y la desviación típica de cada episodio entre semillas
    curves_arr = np.array(all_curves)
    mean_curve = curves_arr.mean(axis=0)
    std_curve = curves_arr.std(axis=0)

    # Aplica una media móvil para reducir las fluctuaciones entre episodios consecutivos
    window = max(1, min(50, ql_episodes // 15))
    kernel = np.ones(window) / window
    smooth_mean = np.convolve(mean_curve, kernel, mode="valid")
    smooth_std = np.convolve(std_curve, kernel, mode="valid")
    episodes_x = np.arange(window - 1, ql_episodes)

    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=150)

    # Representa la evolución media del aprendizaje y su variabilidad entre semillas
    ax.plot(
        episodes_x,
        smooth_mean,
        color="#9467bd",
        linewidth=2.0,
        label="Q-Learning (media móvil)",
    )
    ax.fill_between(
        episodes_x,
        smooth_mean - smooth_std,
        smooth_mean + smooth_std,
        color="#9467bd",
        alpha=0.2,
    )

    # Añade las recompensas de Value Iteration como referencias de planificación
    ax.axhline(
        vi_high_reward,
        color="#1f77b4",
        linestyle="--",
        linewidth=1.8,
        label=f"Value Iteration (gamma=0.95): {vi_high_reward:.1f}",
    )
    ax.axhline(
        vi_low_reward,
        color="#2ca02c",
        linestyle=":",
        linewidth=1.8,
        label=f"Value Iteration (gamma=0.10): {vi_low_reward:.1f}",
    )

    # Configura la presentación de la curva de convergencia
    ax.set_xlabel("Episodio de entrenamiento")
    ax.set_ylabel("Recompensa acumulada en frase 1")
    ax.set_title(
        f"Convergencia de Q-Learning vs. Value Iteration exacto ({seeds} semillas)",
        fontweight="bold",
    )
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", framealpha=0.92)

    # Exporta la gráfica y libera los recursos asociados a la figura
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)
    return output_path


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


def run_experiment_1(
    seeds: int = 30,
    ql_episodes: int = 1500,
    progression: str = "blues_C_standard",
    output_dir: Path = Path("output"),
    export_midi: bool = True,
) -> dict[str, dict[str, tuple[float, float]]]:
    """
    Ejecuta el Experimento 1 completo y exporta CSV, gráficas PNG y MIDIs de muestra.

    Args:
        seeds: Número de semillas aleatorias por configuración.
        ql_episodes: Episodios de entrenamiento por frase para Q-Learning.
        progression: Progresión de blues sobre la que evaluar.
        output_dir: Carpeta donde guardar el CSV y las gráficas.
        export_midi: Si es True, exporta el solo de seed=0 por cada configuración.

    Returns:
        Diccionario con las medias y desviaciones típicas por configuración.
    """
    env = BluesEnvironment(progression_name=progression)
    critic = CriticAgent()

    # Define las configuraciones experimentales y sus respectivos constructores de agentes
    builders = {
        "Random": lambda s: RandomAgent(seed=s),
        "Reactive": lambda s: ReactiveFormalAgent(seed=s),
        "VI (g=0.10)": lambda s: HybridSoloist(
            "formal_soloist", FormalProfile(), planner_type="vi", gamma=0.10, seed=s
        ),
        "VI (g=0.95)": lambda s: HybridSoloist(
            "formal_soloist", FormalProfile(), planner_type="vi", gamma=0.95, seed=s
        ),
        "Q-Learning": lambda s: HybridSoloist(
            "qlearning_soloist",
            FormalProfile(),
            planner_type="qlearning",
            gamma=0.95,
            seed=s,
            ql_episodes=ql_episodes,
        ),
    }

    aggregated: dict[str, dict[str, tuple[float, float]]] = {}
    csv_rows: list[dict[str, str | float]] = []

    print(f"=== Experimento 1: Planificación vs. Aprendizaje (N={seeds} semillas) ===")

    # Evalúa cada configuración sobre el mismo conjunto de semillas
    for name, build_fn in builders.items():
        runs: list[dict[str, float]] = []
        best_score = -1.0
        best_phrases = None
        best_seed = 0

        for seed in range(seeds):
            # Mide el tiempo necesario para generar el solo completo
            t0 = time.perf_counter()
            agent = build_fn(seed)
            phrases = _run_solo(env, agent)

            elapsed_ms = (time.perf_counter() - t0) * 1000.0

            # Evalúa la calidad musical del resultado y registra su coste temporal
            metrics = evaluate_solo(env, phrases, critic)
            metrics["time_ms"] = elapsed_ms
            runs.append(metrics)

            if metrics["composite"] > best_score:
                best_score = metrics["composite"]
                best_phrases = phrases
                best_seed = seed

        # Exporta a MIDI el mejor resultado
        if export_midi and best_phrases is not None:
            export_solo_to_midi(
                env=env,
                phrases=best_phrases,
                output_path=output_dir
                / "exp1_midis"
                / f"exp1_{_slugify(name)}_best_s{best_seed}.mid",
            )

        # Agrega los resultados de todas las semillas mediante media y desviación típica
        stats = aggregate_runs(runs)
        aggregated[name] = stats

        # Prepara una fila con los resultados estadísticos de la configuración actual
        row: dict[str, str | float] = {"config": name}
        for key in (*METRIC_KEYS, "composite", "valid_rate", "time_ms"):
            mean_val, std_val = stats[key]
            row[f"{key}_mean"] = round(mean_val, 4)
            row[f"{key}_std"] = round(std_val, 4)
        csv_rows.append(row)

        # Muestra un resumen de las métricas principales directamente en consola
        print(
            f"{name:12s} | "
            f"Arm={stats['harmony'][0]:.3f}±{stats['harmony'][1]:.3f} | "
            f"Coh={stats['coherence'][0]:.3f}±{stats['coherence'][1]:.3f} | "
            f"Var={stats['variety'][0]:.3f}±{stats['variety'][1]:.3f} | "
            f"Exp={stats['expressivity'][0]:.3f}±{stats['expressivity'][1]:.3f} | "
            f"t={stats['time_ms'][0]:.1f}ms"
        )

    # Exporta los resultados agregados y genera las gráficas del experimento
    csv_path = save_summary_csv(csv_rows, output_dir / "exp1_summary.csv")
    bar_path = _plot_comparison(aggregated, output_dir / "exp1_comparison.png")
    conv_path = _plot_ql_convergence(
        env,
        seeds=min(seeds, 15),
        ql_episodes=ql_episodes,
        output_path=output_dir / "exp1_ql_convergence.png",
    )

    # Informa de las rutas de los archivos generados
    print(f"CSV guardado en: {csv_path}")
    print(f"Gráfica comparativa en: {bar_path}")
    print(f"Curva de convergencia en: {conv_path}")
    return aggregated


def parse_args() -> argparse.Namespace:
    """
    Parsea los argumentos de línea de comandos para el Experimento 1.

    Returns:
        Objeto Namespace con seeds, ql_episodes y output_dir.
    """
    parser = argparse.ArgumentParser(
        description="Experimento 1: Planificación vs. Aprendizaje"
    )
    parser.add_argument(
        "--seeds", type=int, default=30, help="Número de semillas (por defecto 30)."
    )
    parser.add_argument(
        "--ql-episodes",
        type=int,
        default=1500,
        help="Episodios de Q-Learning por frase.",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path("output"), help="Carpeta de salida."
    )
    parser.add_argument(
        "--no-midi",
        action="store_true",
        help="Desactiva la exportación de archivos MIDI de muestra (seed=0).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    # Permite ejecutar el experimento directamente desde la línea de comandos
    args = parse_args()
    run_experiment_1(
        seeds=args.seeds,
        ql_episodes=args.ql_episodes,
        output_dir=args.output_dir,
        export_midi=not args.no_midi,
    )
