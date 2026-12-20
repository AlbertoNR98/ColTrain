# experiments/exp4_game_theory.py
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from experiments.metrics import aggregate_runs, evaluate_solo, save_summary_csv
from src.agents.critic import CriticAgent
from src.agents.director import DirectorBDI
from src.agents.dishonest import DishonestSoloist
from src.agents.profiles import ExpressiveProfile, FormalProfile
from src.agents.soloist import HybridSoloist
from src.music.environment import BluesEnvironment
from src.music.midi_export import export_solo_to_midi
from src.protocol.acl import Performative
from src.protocol.bus import MessageBus

# Parámetros de la función de pago de cada jugador
# u_i = WIN_BONUS * win_i + BAND_SHARE * Q * active_i - effort_i
WIN_BONUS = 0.65
BAND_SHARE = 1.00
COOP_EFFORT_COST = 0.20
DEFECT_EFFORT_COST = 0.00


def _build_agent(role: str, strategy: str, seed: int):
    """
    Crea un agente según su rol y estrategia.

    Args:
        role: Rol del jugador ('p1' o 'p2').
        strategy: Estrategia del jugador ('C' o 'D').
        seed: Semilla para controlar la aleatoriedad.

    Returns:
        Agente configurado con la estrategia indicada.
    """
    agent_id = "player_1" if role == "p1" else "player_2"

    if strategy == "C":
        profile = FormalProfile() if role == "p1" else ExpressiveProfile()
        return HybridSoloist(
            agent_id=agent_id, profile=profile, planner_type="vi", gamma=0.95, seed=seed
        )

    return DishonestSoloist(
        agent_id=agent_id,
        inflated_claim=0.97,
        bait_and_switch=True,
        seed=seed,
    )


def _compute_game_payoffs(
    env: BluesEnvironment,
    director: DirectorBDI,
    bus: MessageBus,
    phrases: list,
    critic: CriticAgent,
    strat_1: str,
    strat_2: str,
) -> dict[str, float]:
    """
    Calcula el pago medio de cada jugador y la calidad musical del solo.

    Cada jugador recibe una recompensa por ganar y otra por participar.
    Además, se resta el coste de esfuerzo cuando coopera.

    Args:
        env: Entorno musical BluesEnvironment.
        director: DirectorBDI que ha gestionado la sesión.
        bus: MessageBus con los mensajes intercambiados durante la sesión.
        phrases: Frases generadas durante el solo.
        critic: Evaluador musical CriticAgent.
        strat_1: Estrategia del jugador 1 ('C' o 'D').
        strat_2: Estrategia del jugador 2 ('C' o 'D').

    Returns:
        Diccionario con los pagos de ambos jugadores, el bienestar total
        y las métricas de calidad musical.
    """
    trace = bus.get_trace()

    # Guarda qué jugadores fueron invitados a cada frase
    invited_by_phrase: dict[int, set[str]] = {}
    for msg in trace:
        if msg["performative"] == Performative.CFP.value:
            pid = int(msg["content"]["spec"]["phrase_id"])
            invited_by_phrase.setdefault(pid, set()).add(msg["receiver"])

    prev_pitch: int | None = None
    payoff_1_total = 0.0
    payoff_2_total = 0.0

    for phrase in sorted(phrases, key=lambda p: p.phrase_id):
        spec = env.get_phrase_spec(phrase_id=phrase.phrase_id, prev_pitch=prev_pitch)
        m = critic.evaluate(phrase, spec)
        phrase_quality = sum(m.values()) / len(m)

        # Actualiza la última nota para evaluar la siguiente frase
        if phrase.sounded_events:
            prev_pitch = phrase.sounded_events[-1].pitch

        active_agents = invited_by_phrase.get(
            phrase.phrase_id, {"player_1", "player_2"}
        )
        p1_active = 1.0 if "player_1" in active_agents else 0.0
        p2_active = 1.0 if "player_2" in active_agents else 0.0

        # Comprueba quién ha ganado la frase
        p1_win = 1.0 if phrase.author_id == "player_1" else 0.0
        p2_win = 1.0 if phrase.author_id == "player_2" else 0.0

        # Aplica el coste de esfuerzo solo a quienes cooperan y participan
        c1 = (
            COOP_EFFORT_COST
            if (strat_1 == "C" and p1_active > 0)
            else DEFECT_EFFORT_COST
        )
        c2 = (
            COOP_EFFORT_COST
            if (strat_2 == "C" and p2_active > 0)
            else DEFECT_EFFORT_COST
        )

        payoff_1_total += (
            WIN_BONUS * p1_win + BAND_SHARE * phrase_quality * p1_active - c1
        )
        payoff_2_total += (
            WIN_BONUS * p2_win + BAND_SHARE * phrase_quality * p2_active - c2
        )

    # Calcula los pagos medios por frase
    n = max(1, len(phrases))
    solo_metrics = evaluate_solo(env, phrases, critic)
    p1_mean = payoff_1_total / n
    p2_mean = payoff_2_total / n

    return {
        "payoff_p1": p1_mean,
        "payoff_p2": p2_mean,
        "total_welfare": p1_mean + p2_mean,
        "solo_quality": solo_metrics["composite"],
        "harmony": solo_metrics["harmony"],
        "expressivity": solo_metrics["expressivity"],
    }


def _plot_nash_vs_pareto(
    results: dict[str, dict[str, dict[str, tuple[float, float]]]],
    output_path: Path,
) -> Path:
    """
    Genera una gráfica para comparar los pagos y la calidad musical.

    Args:
        results: Resultados agrupados por régimen, perfil estratégico y métrica.
        output_path: Ruta donde se guardará la gráfica.

    Returns:
        Ruta del archivo PNG generado.
    """
    profiles = ["(C, C)", "(C, D)", "(D, C)", "(D, D)"]
    x = np.arange(len(profiles))
    width = 0.35

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.9), dpi=150)

    # Compara el pago del jugador 1 en los dos regímenes
    p1_norep = [results["NoRep_Unverified"][p]["payoff_p1"][0] for p in profiles]
    p1_rep = [results["Repeated_WithRep"][p]["payoff_p1"][0] for p in profiles]

    ax1.bar(
        x - width / 2,
        p1_norep,
        width,
        label="Sin reputación (Nash = (D, D))",
        color="#d62728",
        alpha=0.88,
    )
    ax1.bar(
        x + width / 2,
        p1_rep,
        width,
        label="Con reputación BDI (Nash = (C, C))",
        color="#2ca02c",
        alpha=0.88,
    )
    ax1.axhline(0.0, color="#333333", linewidth=0.8)
    ax1.set_xticks(x)
    ax1.set_xticklabels(profiles, fontsize=10)
    ax1.set_ylabel("Pago medio por frase (Jugador 1)")
    ax1.set_title("Incentivos estratégicos (Pago Jugador 1)", fontweight="bold")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.legend(framealpha=0.92, fontsize=8.5, loc="upper right")

    # Compara la calidad musical de los solos obtenidos
    q_norep = [results["NoRep_Unverified"][p]["solo_quality"][0] for p in profiles]
    q_rep = [results["Repeated_WithRep"][p]["solo_quality"][0] for p in profiles]

    ax2.bar(
        x - width / 2,
        q_norep,
        width,
        label="Sin reputación",
        color="#d62728",
        alpha=0.88,
    )
    ax2.bar(
        x + width / 2,
        q_rep,
        width,
        label="Con reputación BDI",
        color="#2ca02c",
        alpha=0.88,
    )
    ax2.set_xticks(x)
    ax2.set_xticklabels(profiles, fontsize=10)
    ax2.set_ylim(0.0, 1.05)
    ax2.set_ylabel("Calidad musical media [0, 1]")
    ax2.set_title("Calidad musical del solo resultante", fontweight="bold")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.legend(framealpha=0.92, fontsize=8.5, loc="upper right")

    fig.suptitle(
        "Experimento 4: Equilibrio de Nash egoísta vs. Óptimo de Pareto con reputación",
        fontweight="bold",
        fontsize=11.5,
    )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)

    return output_path


def run_experiment_4(
    seeds: int = 30,
    progression: str = "blues_C_standard",
    output_dir: Path = Path("output"),
    export_midi: bool = True,
) -> dict[str, dict[str, dict[str, tuple[float, float]]]]:
    """
    Ejecuta el Experimento 4 con los cuatro perfiles estratégicos en ambos regímenes.

    Args:
        seeds: Número de semillas aleatorias utilizadas en las simulaciones.
        progression: Progresión de blues utilizada en el experimento.
        output_dir: Carpeta donde se guardan los resultados y archivos MIDI.
        export_midi: Si es True, exporta muestras MIDI de (C, C) y (D, D).

    Returns:
        Resultados agrupados por régimen, perfil estratégico y métrica,
        con la media y desviación estándar de cada una.
    """
    env = BluesEnvironment(progression_name=progression)
    critic = CriticAgent()

    regimes = {
        "NoRep_Unverified": {"use_verification": False, "use_pareto": False},
        "Repeated_WithRep": {"use_verification": True, "use_pareto": True},
    }
    strategy_pairs = [("C", "C"), ("C", "D"), ("D", "C"), ("D", "D")]

    results: dict[str, dict[str, dict[str, tuple[float, float]]]] = {}
    csv_rows: list[dict[str, str | float]] = []

    print(
        f"=== Experimento 4: Equilibrio de Nash vs. Óptimo de Pareto (N={seeds} semillas) ==="
    )

    for regime_name, r_cfg in regimes.items():
        results[regime_name] = {}
        print(f"--- Régimen: {regime_name} ---")

        for s1, s2 in strategy_pairs:
            label = f"({s1}, {s2})"
            runs: list[dict[str, float]] = []
            best_score = -1.0
            best_phrases = None
            best_seed = 0

            for seed in range(seeds):
                bus = MessageBus()
                director = DirectorBDI(
                    bus=bus,
                    critic=critic,
                    use_pareto=r_cfg["use_pareto"],
                    use_verification=r_cfg["use_verification"],
                )

                p1 = _build_agent("p1", s1, seed=seed)
                p2 = _build_agent("p2", s2, seed=seed + 1000)

                # Alterna el orden para evitar favorecer siempre al mismo jugador
                participants = [p1, p2] if seed % 2 == 0 else [p2, p1]

                phrases = director.compose_solo(
                    env=env, participants=participants, num_candidates=2
                )

                payoffs = _compute_game_payoffs(
                    env, director, bus, phrases, critic, s1, s2
                )
                if payoffs["solo_quality"] > best_score:
                    best_score = payoffs["solo_quality"]
                    best_phrases = phrases
                    best_seed = seed
                runs.append(payoffs)

            # Guarda ejemplos MIDI de los perfiles de cooperación y defección
            if (
                export_midi
                and best_phrases is not None
                and label in ("(C, C)", "(D, D)")
            ):
                tag = f"{regime_name.lower()}_{s1.lower()}{s2.lower()}"
                export_solo_to_midi(
                    env=env,
                    phrases=best_phrases,
                    output_path=output_dir
                    / "exp4_midis"
                    / f"exp4_{tag}_best_s{best_seed}.mid",
                )

            # Resume los resultados de todas las semillas
            stats = aggregate_runs(runs)
            results[regime_name][label] = stats

            row: dict[str, str | float] = {
                "regime": regime_name,
                "profile": label,
            }

            for key in (
                "payoff_p1",
                "payoff_p2",
                "total_welfare",
                "solo_quality",
                "harmony",
                "expressivity",
            ):
                mean_val, std_val = stats[key]
                row[f"{key}_mean"] = round(mean_val, 4)
                row[f"{key}_std"] = round(std_val, 4)

            csv_rows.append(row)

            print(
                f"  {label} | "
                f"u1={stats['payoff_p1'][0]:+.3f} | u2={stats['payoff_p2'][0]:+.3f} | "
                f"W={stats['total_welfare'][0]:+.3f} | Q_solo={stats['solo_quality'][0]:.3f}"
            )

    # Guarda los resultados en CSV y genera la gráfica comparativa
    csv_path = save_summary_csv(csv_rows, output_dir / "exp4_summary.csv")
    fig_path = _plot_nash_vs_pareto(results, output_dir / "exp4_nash_vs_pareto.png")

    print(f"CSV guardado en: {csv_path}")
    print(f"Gráfica guardada en: {fig_path}")

    return results


def parse_args() -> argparse.Namespace:
    """
    Lee los argumentos recibidos desde la línea de comandos.

    Returns:
        Argumentos configurados para ejecutar el experimento.
    """
    parser = argparse.ArgumentParser(
        description="Experimento 4: Nash vs. Pareto en Juego Repetido"
    )
    parser.add_argument(
        "--seeds", type=int, default=30, help="Número de semillas (por defecto 30)."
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
    args = parse_args()

    run_experiment_4(
        seeds=args.seeds,
        output_dir=args.output_dir,
        export_midi=not args.no_midi,
    )
