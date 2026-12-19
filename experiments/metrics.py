# experiments/metrics.py
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from src.agents.critic import CriticAgent
from src.music.environment import BluesEnvironment
from src.music.models import Phrase

# Métricas utilizadas para evaluar la calidad musical de las frases
METRIC_KEYS: tuple[str, ...] = ("harmony", "coherence", "variety", "expressivity")


def evaluate_solo(
    env: BluesEnvironment,
    phrases: list[Phrase],
    critic: CriticAgent,
) -> dict[str, float]:
    """
    Evalúa un solo completo de 12 compases promediando las métricas del Crítico.

    Args:
        env: Entorno BluesEnvironment correspondiente a la progresión ejecutada.
        phrases: Lista ordenada de frases que conforman el solo.
        critic: Instancia de CriticAgent usada como evaluador determinista.

    Returns:
        Diccionario con la media de cada métrica ('harmony', 'coherence', 'variety',
        'expressivity'), la media global ('composite') y la tasa de validez ('valid_rate').

    Raises:
        ValueError: Si la lista de frases está vacía.
    """
    if not phrases:
        raise ValueError("No se puede evaluar un solo sin frases.")

    # Se garantiza el orden cronológico para mantener la continuidad entre frases
    ordered = sorted(phrases, key=lambda p: p.phrase_id)
    prev_pitch: int | None = None
    per_phrase_metrics: list[dict[str, float]] = []
    valid_count = 0

    for phrase in ordered:
        # Cada frase se evalúa con su especificación y la última nota de la frase anterior
        spec = env.get_phrase_spec(phrase_id=phrase.phrase_id, prev_pitch=prev_pitch)
        is_valid, _ = critic.check_hard_constraints(phrase, spec)

        # La validez se contabiliza independientemente de la puntuación musical obtenida
        if is_valid:
            valid_count += 1

        metrics = critic.evaluate(phrase, spec)
        per_phrase_metrics.append(metrics)

        # Se utiliza la última nota sonora como referencia para la siguiente frase
        if phrase.sounded_events:
            prev_pitch = phrase.sounded_events[-1].pitch

    # Se calcula la media de cada dimensión musical a partir de las evaluaciones individuales
    summary: dict[str, float] = {
        key: float(np.mean([m[key] for m in per_phrase_metrics]))
        for key in METRIC_KEYS
    }

    # La puntuación compuesta representa la media de las cuatro dimensiones evaluadas
    summary["composite"] = float(np.mean([summary[k] for k in METRIC_KEYS]))

    # La tasa de validez expresa la proporción de frases que cumplen todas las restricciones duras
    summary["valid_rate"] = valid_count / len(ordered)
    return summary


def aggregate_runs(runs: list[dict[str, float]]) -> dict[str, tuple[float, float]]:
    """
    Calcula la media y desviación típica de cada métrica a lo largo de N ejecuciones.

    Args:
        runs: Lista de diccionarios de métricas (uno por semilla ejecutada).

    Returns:
        Diccionario {métrica: (media, desviación_típica)}.

    Raises:
        ValueError: Si la lista de ejecuciones está vacía.
    """
    if not runs:
        raise ValueError("La lista de ejecuciones está vacía.")

    # Se utilizan las métricas de la primera ejecución como referencia para agregar los resultados
    keys = runs[0].keys()
    return {
        key: (
            float(np.mean([r[key] for r in runs])),
            float(np.std([r[key] for r in runs])),
        )
        for key in keys
    }


def save_summary_csv(
    rows: list[dict[str, str | float]],
    output_path: str | Path,
) -> Path:
    """
    Guarda una tabla de resultados agregados en formato CSV.

    Args:
        rows: Lista de diccionarios con las mismas columnas.
        output_path: Ruta de destino del archivo .csv.

    Returns:
        Objeto Path apuntando al archivo CSV creado.

    Raises:
        ValueError: Si rows está vacío.
    """
    if not rows:
        raise ValueError("No hay filas que exportar al CSV.")

    dest = Path(output_path)

    # Se crean los directorios intermedios para permitir exportar a rutas nuevas
    dest.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())

    # Se utiliza la primera fila para definir la estructura común de columnas del archivo
    with dest.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return dest