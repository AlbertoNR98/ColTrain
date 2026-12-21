# src/music/visualizer.py
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Permite generar imágenes sin entorno gráfico (headless)
import matplotlib.patches as patches
import matplotlib.pyplot as plt

from src.music.environment import BluesEnvironment
from src.music.models import Phrase
from src.music.theory import midi_to_name

# Define colores para cada agente autor de frases, utilizados en la visualización del piano roll
AGENT_COLORS: dict[str, str] = {
    "formal_soloist": "#1f77b4",  # Azul
    "expressive_soloist": "#ff7f0e",  # Naranja
    "dishonest_soloist": "#d62728",  # Rojo
    "reactive_formal": "#2ca02c",  # Verde
    "random_agent": "#7f7f7f",  # Gris
    "qlearning_soloist": "#9467bd",  # Morado
}


def plot_piano_roll(
    env: BluesEnvironment,
    phrases: list[Phrase],
    output_path: str | Path,
    title: str = "ColTrain — Piano Roll del Solo (12 compases)",
) -> Path:
    """
    Genera y guarda una representación visual del solo en formato Piano Roll.

    Cada nota se muestra como un rectángulo cuya posición indica cuándo
    suena y qué altura tiene. Además, utilizamos un color diferente para
    identificar al agente que ha generado cada frase.

    El gráfico también muestra los acordes de cada compás y separa
    visualmente las distintas frases de la pieza.

    Args:
        env: Entorno BluesEnvironment con la estructura temporal (rejilla) y progresión de acordes.
        phrases: Lista de frases que conforman el solo a visualizar.
        output_path: Ruta de destino para la imagen PNG.
        title: Título superior del gráfico.

    Returns:
        Objeto Path apuntando a la imagen PNG generada.
    """
    fig, ax = plt.subplots(figsize=(14, 5.5), dpi=150)

    seen_authors: dict[str, str] = {}

    # Dibuja cada frase en el gráfico, coloreando según el autor y respetando la posición temporal
    for phrase in sorted(phrases, key=lambda p: p.phrase_id):
        phrase_offset = phrase.phrase_id * env.steps_per_phrase
        color = AGENT_COLORS.get(phrase.author_id, "#17becf")
        seen_authors[phrase.author_id] = color

        # Representa cada evento de nota de la frase como un rectángulo en el gráfico
        for ev in phrase.events:
            if ev.is_rest or ev.pitch is None:
                continue
            rect = patches.Rectangle(
                (phrase_offset + ev.start_step, ev.pitch - 0.4),
                width=ev.duration_steps - 0.08,
                height=0.8,
                facecolor=color,
                edgecolor="#222222",
                linewidth=0.7,
                alpha=0.9,
            )
            ax.add_patch(rect)

    # Líneas verticales por compás y líneas más marcadas por frase (cada 2 compases)
    for bar_idx in range(env.num_bars + 1):
        x = bar_idx * env.steps_per_bar
        is_phrase_border = (bar_idx % env.bars_per_phrase) == 0
        ax.axvline(
            x=x,
            color="#333333" if is_phrase_border else "#bbbbbb",
            linestyle="-" if is_phrase_border else "--",
            linewidth=1.2 if is_phrase_border else 0.7,
            zorder=0,
        )
        if bar_idx < env.num_bars:
            chord_name = env.bar_chords[bar_idx].name
            ax.text(
                x + env.steps_per_bar / 2,
                env.max_pitch + 0.8,
                f"C{bar_idx + 1}: {chord_name}",
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
                color="#222222",
            )

    ax.set_xlim(0, env.total_steps)
    ax.set_ylim(env.min_pitch - 1, env.max_pitch + 2.5)

    # Eje Y con nombres de notas legibles cada 2 semitonos
    yticks = list(range(env.min_pitch, env.max_pitch + 1, 2))
    ax.set_yticks(yticks)
    ax.set_yticklabels([midi_to_name(p) for p in yticks], fontsize=8)

    # Eje X marcado por compases
    xticks = [b * env.steps_per_bar for b in range(env.num_bars + 1)]
    ax.set_xticks(xticks)
    ax.set_xticklabels(
        [
            f"Compás {b + 1}" if b < env.num_bars else "Fin"
            for b in range(env.num_bars + 1)
        ],
        fontsize=8,
    )

    ax.set_xlabel("Tiempo (compases / rejilla de corcheas)")
    ax.set_ylabel("Altura (MIDI)")
    ax.set_title(title, pad=18, fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.4)

    # Añade una leyenda para identificar a los autores de las frases si hay más de uno
    if seen_authors:
        legend_handles = [
            patches.Patch(facecolor=color, edgecolor="#222222", label=author)
            for author, color in seen_authors.items()
        ]
        ax.legend(
            handles=legend_handles, loc="lower right", framealpha=0.92, fontsize=8.5
        )

    # Ajusta el diseño y guarda la figura en la ruta especificada
    plt.tight_layout()
    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest)
    plt.close(fig)
    return dest
