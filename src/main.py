# src/main.py
from __future__ import annotations

import argparse
from pathlib import Path

from src.agents.base import BaseSoloist
from src.agents.baselines import RandomAgent, ReactiveFormalAgent
from src.agents.critic import CriticAgent
from src.agents.director import DirectorBDI
from src.agents.dishonest import DishonestSoloist
from src.agents.profiles import ExpressiveProfile, FormalProfile
from src.agents.soloist import HybridSoloist
from src.music.environment import BluesEnvironment
from src.music.midi_export import export_solo_to_midi
from src.music.models import Phrase
from src.music.theory import PROGRESSIONS
from src.music.visualizer import plot_piano_roll
from src.protocol.bus import MessageBus
from src.protocol.cnp import ContractNetProtocol


def _build_single_agent(mode: str, seed: int, gamma: float) -> BaseSoloist:
    """
    Instancia el agente solista correspondiente al modo CLI seleccionado.

    Args:
        mode: Identificador del modo ('random', 'reactive', 'formal_vi',
            'expressive_vi' o 'qlearning').
        seed: Semilla aleatoria para reproducibilidad.
        gamma: Factor de descuento temporal para agentes MDP/RL.

    Returns:
        Instancia de BaseSoloist lista para generar frases.

    Raises:
        ValueError: Si el modo solicitado no está soportado.
    """
    if mode == "random":
        return RandomAgent(seed=seed)
    if mode == "reactive":
        return ReactiveFormalAgent(seed=seed)
    if mode == "formal_vi":
        return HybridSoloist(
            agent_id="formal_soloist",
            profile=FormalProfile(),
            planner_type="vi",
            gamma=gamma,
            seed=seed,
        )
    if mode == "expressive_vi":
        return HybridSoloist(
            agent_id="expressive_soloist",
            profile=ExpressiveProfile(),
            planner_type="vi",
            gamma=gamma,
            seed=seed,
        )
    if mode == "qlearning":
        return HybridSoloist(
            agent_id="qlearning_soloist",
            profile=FormalProfile(),
            planner_type="qlearning",
            gamma=gamma,
            seed=seed,
        )
    raise ValueError(f"Modo desconocido: {mode}")


def run_single_agent(
    mode: str,
    progression: str,
    seed: int,
    output_dir: Path,
    bpm: int,
    gamma: float = 0.95,
) -> None:
    """
    Ejecuta un agente individual sobre un blues de 12 compases y exporta MIDI,
    PNG y métricas.

    Args:
        mode: Modo de ejecución seleccionado por CLI.
        progression: Nombre de la progresión registrada en PROGRESSIONS.
        seed: Semilla aleatoria para reproducibilidad.
        output_dir: Carpeta donde guardar el archivo MIDI y el Piano Roll.
        bpm: Tempo de exportación MIDI en negras por minuto.
        gamma: Factor de descuento temporal para planificadores MDP/RL.
    """
    env = BluesEnvironment(progression_name=progression)
    critic = CriticAgent()

    agent = _build_single_agent(mode=mode, seed=seed, gamma=gamma)

    phrases: list[Phrase] = []
    prev_pitch: int | None = None
    all_metrics: list[dict[str, float]] = []

    print(
        f"=== ColTrain | modo={mode} | gamma={gamma} | progresión={progression} | seed={seed} ==="
    )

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
    avg = {k: sum(m[k] for m in all_metrics) / len(all_metrics) for k in all_metrics[0]}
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
        title=f"ColTrain ({mode}, gamma={gamma}) — {progression} (seed={seed})",
    )
    print(f"MIDI guardado en: {midi_path}")
    print(f"Piano Roll guardado en: {png_path}")


def run_cnp_collaboration(
    progression: str,
    seed: int,
    output_dir: Path,
    bpm: int,
    gamma: float = 0.95,
) -> None:
    """
    Ejecuta una sesión colaborativa de 12 compases mediante Contract Net Protocol.

    Dos solistas híbridos (Formal y Expresivo) compiten por cada frase a través del
    MessageBus. Exporta el MIDI, el Piano Roll coloreado por autor y la traza JSON.

    Args:
        progression: Nombre de la progresión registrada en PROGRESSIONS.
        seed: Semilla aleatoria para reproducibilidad.
        output_dir: Carpeta de salida para MIDI, PNG y traza JSON.
        bpm: Tempo MIDI en negras por minuto.
        gamma: Factor de descuento temporal para los solistas MDP.
    """
    env = BluesEnvironment(progression_name=progression)
    critic = CriticAgent()
    bus = MessageBus()
    cnp = ContractNetProtocol(bus=bus, manager_id="cnp_manager", critic=critic)

    participants = [
        HybridSoloist(
            agent_id="formal_soloist",
            profile=FormalProfile(),
            planner_type="vi",
            gamma=gamma,
            seed=seed,
        ),
        HybridSoloist(
            agent_id="expressive_soloist",
            profile=ExpressiveProfile(),
            planner_type="vi",
            gamma=gamma,
            seed=seed + 1000,
        ),
    ]

    phrases: list[Phrase] = []
    prev_pitch: int | None = None
    all_metrics: list[dict[str, float]] = []

    print(
        f"=== ColTrain | modo=cnp | gamma={gamma} | progresión={progression} | seed={seed} ==="
    )

    # Cada ronda corresponde a una frase de la composición
    for phrase_id in range(env.num_phrases):
        # La especificación tiene en cuenta la última nota de la frase anterior
        spec = env.get_phrase_spec(phrase_id=phrase_id, prev_pitch=prev_pitch)

        # Los solistas presentan dos alternativas y el protocolo selecciona la ganadora
        result = cnp.run_round(
            spec=spec,
            participants=participants,
            num_candidates=2,
        )

        # La composición no puede continuar si ningún solista consigue entregar una frase
        if result.delivered_phrase is None:
            raise RuntimeError(f"La ronda CNP de la frase {phrase_id} quedó desierta.")

        phrase = result.delivered_phrase

        # Se comprueba que la frase cumple las restricciones y se calculan sus métricas
        valid, errors = critic.check_hard_constraints(phrase, spec)
        metrics = critic.evaluate(phrase, spec)
        all_metrics.append(metrics)
        phrases.append(phrase)

        # Se utiliza la última nota generada como referencia para la siguiente frase
        if phrase.sounded_events:
            prev_pitch = phrase.sounded_events[-1].pitch

        status = "OK" if valid else f"FAIL ({errors})"

        # Se muestran el agente seleccionado, las ofertas recibidas y la calidad de la frase
        print(
            f"Frase {phrase_id + 1}/6 [ganador={result.winner_id} | "
            f"ofertas={len(result.proposals)}] -> {status} | "
            f"Arm={metrics['harmony']:.2f} Coh={metrics['coherence']:.2f} "
            f"Var={metrics['variety']:.2f} Exp={metrics['expressivity']:.2f}"
        )

    # Se calcula la media de cada métrica para valorar el resultado global
    avg = {k: sum(m[k] for m in all_metrics) / len(all_metrics) for k in all_metrics[0]}
    print(
        f"Media global -> Arm={avg['harmony']:.3f} | Coh={avg['coherence']:.3f} | "
        f"Var={avg['variety']:.3f} | Exp={avg['expressivity']:.3f}"
    )

    # Se exporta la composición completa en formato MIDI
    midi_path = export_solo_to_midi(
        env=env,
        phrases=phrases,
        output_path=output_dir / f"solo_cnp_{progression}_s{seed}.mid",
        bpm=bpm,
    )

    # Se genera una imagen del Piano Roll para visualizar las frases de la composición
    png_path = plot_piano_roll(
        env=env,
        phrases=phrases,
        output_path=output_dir / f"piano_roll_cnp_{progression}_s{seed}.png",
        title=f"ColTrain (CNP, gamma={gamma}) — {progression} (seed={seed})",
    )

    # Se guarda el historial de mensajes para poder consultar el desarrollo de la negociación
    trace_path = bus.export_trace(output_dir / f"trace_cnp_{progression}_s{seed}.json")

    print(f"MIDI guardado en: {midi_path}")
    print(f"Piano Roll guardado en: {png_path}")
    print(f"Traza ACL guardada en: {trace_path} ({len(bus.get_trace())} mensajes)")


def run_bdi_collaboration(
    progression: str,
    seed: int,
    output_dir: Path,
    bpm: int,
    gamma: float = 0.95,
    with_dishonest: bool = False,
) -> None:
    """Ejecuta el MAS completo con DirectorBDI, Frente de Pareto y reputación.

    Args:
        progression: Nombre de la progresión registrada en PROGRESSIONS.
        seed: Semilla aleatoria para reproducibilidad.
        output_dir: Carpeta de salida para MIDI, PNG y traza JSON.
        bpm: Tempo MIDI en negras por minuto.
        gamma: Factor de descuento temporal para los solistas MDP.
        with_dishonest: Si es True, añade un DishonestSoloist con engaño bait-and-switch.
    """
    env = BluesEnvironment(progression_name=progression)
    critic = CriticAgent()
    bus = MessageBus()
    director = DirectorBDI(
        bus=bus, critic=critic, use_pareto=True, use_verification=True
    )

    participants: list = [
        HybridSoloist(
            agent_id="formal_soloist",
            profile=FormalProfile(),
            planner_type="vi",
            gamma=gamma,
            seed=seed,
        ),
        HybridSoloist(
            agent_id="expressive_soloist",
            profile=ExpressiveProfile(),
            planner_type="vi",
            gamma=gamma,
            seed=seed + 1000,
        ),
    ]
    if with_dishonest:
        participants.append(
            DishonestSoloist(
                agent_id="dishonest_soloist",
                inflated_claim=0.97,
                bait_and_switch=True,
                seed=seed + 2000,
            )
        )

    tag = "bdi_dishonest" if with_dishonest else "bdi"
    print(
        f"=== ColTrain | modo={tag} | gamma={gamma} | progresión={progression} | seed={seed} ==="
    )
    phrases = director.compose_solo(
        env=env, participants=participants, num_candidates=2
    )

    prev_pitch: int | None = None
    all_metrics: list[dict[str, float]] = []
    for phrase in phrases:
        spec = env.get_phrase_spec(phrase_id=phrase.phrase_id, prev_pitch=prev_pitch)
        valid, errors = critic.check_hard_constraints(phrase, spec)
        metrics = critic.evaluate(phrase, spec)
        all_metrics.append(metrics)
        if phrase.sounded_events:
            prev_pitch = phrase.sounded_events[-1].pitch

        status = "OK" if valid else f"FAIL ({errors})"
        print(
            f"Frase {phrase.phrase_id + 1}/6 [ganador={phrase.author_id}] -> {status} | "
            f"Arm={metrics['harmony']:.2f} Coh={metrics['coherence']:.2f} "
            f"Var={metrics['variety']:.2f} Exp={metrics['expressivity']:.2f}"
        )

    avg = {k: sum(m[k] for m in all_metrics) / len(all_metrics) for k in all_metrics[0]}
    print(
        f"Media global -> Arm={avg['harmony']:.3f} | Coh={avg['coherence']:.3f} | "
        f"Var={avg['variety']:.3f} | Exp={avg['expressivity']:.3f}"
    )
    print(f"Victorias por agente: {director.beliefs.win_counts}")
    print(f"Reputación final:     {director.beliefs.reputation}")
    print(
        f"Replanificaciones (re-CFP): {director.beliefs.replan_count} | "
        f"Incidentes detectados: {len(director.beliefs.fraud_events)}"
    )

    midi_path = export_solo_to_midi(
        env=env,
        phrases=phrases,
        output_path=output_dir / f"solo_{tag}_{progression}_s{seed}.mid",
        bpm=bpm,
    )
    png_path = plot_piano_roll(
        env=env,
        phrases=phrases,
        output_path=output_dir / f"piano_roll_{tag}_{progression}_s{seed}.png",
        title=f"ColTrain ({tag}, gamma={gamma}) — {progression} (seed={seed})",
    )
    trace_path = bus.export_trace(
        output_dir / f"trace_{tag}_{progression}_s{seed}.json"
    )

    print(f"MIDI guardado en: {midi_path}")
    print(f"Piano Roll guardado en: {png_path}")
    print(f"Traza ACL guardada en: {trace_path} ({len(bus.get_trace())} mensajes)")


def parse_args() -> argparse.Namespace:
    """
    Parsea los argumentos de línea de comandos para ejecutar ColTrain.

    Returns:
        Objeto Namespace con los parámetros de configuración.
    """
    parser = argparse.ArgumentParser(
        description="ColTrain — Generador MAS de solos de blues"
    )
    parser.add_argument(
        "--mode",
        choices=[
            "random",
            "reactive",
            "formal_vi",
            "expressive_vi",
            "qlearning",
            "cnp",
            "bdi",
        ],
        default="formal_vi",
        help="Modo de generación a ejecutar.",
    )
    parser.add_argument(
        "--progression",
        choices=list(PROGRESSIONS.keys()),
        default="blues_C_standard",
        help="Progresión de blues de 12 compases.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Semilla aleatoria.")
    parser.add_argument(
        "--gamma", type=float, default=0.95, help="Factor de descuento MDP/RL."
    )
    parser.add_argument("--bpm", type=int, default=110, help="Tempo MIDI en BPM.")
    parser.add_argument(
        "--output-dir", type=Path, default=Path("output"), help="Carpeta de salida."
    )
    parser.add_argument(
        "--with-dishonest",
        action="store_true",
        help="Añade un solista deshonesto (solo en --mode bdi).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.mode == "cnp":
        run_cnp_collaboration(
            progression=args.progression,
            seed=args.seed,
            output_dir=args.output_dir,
            bpm=args.bpm,
            gamma=args.gamma,
        )
    elif args.mode == "bdi":
        run_bdi_collaboration(
            progression=args.progression,
            seed=args.seed,
            output_dir=args.output_dir,
            bpm=args.bpm,
            gamma=args.gamma,
            with_dishonest=args.with_dishonest,
        )
    else:
        run_single_agent(
            mode=args.mode,
            progression=args.progression,
            seed=args.seed,
            output_dir=args.output_dir,
            bpm=args.bpm,
            gamma=args.gamma,
        )
