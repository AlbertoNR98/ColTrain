# ColTrain

Sistema Multiagente (MAS) para la generación colaborativa de solos de blues de 12 compases, desarrollado como proyecto de la asignatura **Síntesis, Verificación y Razonamiento de Agentes Inteligentes (SVRAI)**, correspondiente al **Máster Universitario en Lógica, Computación e Inteligencia Artificial** de la Universidad de Sevilla.

El sistema combina conceptos de teoría musical con un enfoque multiagente, en el que distintos agentes colaboran para generar, proponer y evaluar frases melódicas, dando lugar a solos musicalmente coherentes y expresivos.

## Características principales
- **Entorno musical:** generación de solos sobre estructuras de blues de 12 compases, organizados en unidades rítmicas de corcheas.
- **Fundamentos de teoría musical:** representación y utilización de conceptos de armonía, escalas y relaciones entre acordes y melodías.
- **Arquitectura multiagente:** colaboración entre agentes especializados en el contexto armónico, la composición melódica (reactiva, deliberativa y por aprendizaje), la comunicación estructurada (ACL y Contract Net Protocol), la coordinación BDI con reputación y la evaluación musical.

### Agentes del sistema
El sistema está compuesto por cuatro tipos de agente:

#### 1. Agente armónico
Genera una progresión de acordes que sirve como acompañamiento y establece el contexto armónico sobre el que se construye el solo.

#### 2. Agentes melódicos
Crean frases musicales de dos compases que, mediante su combinación, construyen el solo completo.

Se implementan las siguientes estrategias de generación:
- ***Random***: selecciona notas y duraciones de manera aleatoria. Permite establecer una semilla (*seed*) para garantizar la reproducibilidad de los resultados.
- ***Reactive***: utiliza una estrategia reactiva sencilla, seleccionando las notas en función del contexto musical presente (acorde actual, modo armónico y última nota). No incorpora planificación a largo plazo.
- **Solistas híbridos con planificación MDP (*Value Iteration*)** (`formal_vi` y `expressive_vi`): siguen una arquitectura en tres capas (Reactiva, Deliberativa y Social) y resuelven un Proceso de Decisión de Markov mediante *Value Iteration* estándar:
  - ***Formal*** (`formal_vi`): prioriza la estabilidad armónica, notas del acorde en tiempos fuertes, pulso regular y contornos melódicos suaves.
  - ***Expresivo*** (`expressive_vi`): prioriza *blue notes*, síncopas, silencios de fraseo, articulaciones (*bend* y *vibrato*) y arcos melódicos amplios.
- **Aprendiz por refuerzo (*Q-Learning*)** (`qlearning`): solista híbrido cuya capa deliberativa aprende a improvisar por prueba y error mediante *Q-Learning* tabular con exploración $\varepsilon$-greedy, sin conocer de antemano el modelo del entorno.
- **Solista deshonesto / oportunista** (`DishonestSoloist`): agente adversarial diseñado para los experimentos de verificación y reputación que infla su utilidad declarada (`claimed_utility`) y puede realizar engaño *bait-and-switch* entre la propuesta (`PROPOSE`) y la entrega (`INFORM`).

#### 3. Agente crítico
Evalúa las propuestas melódicas generadas por los agentes mediante verificación de restricciones duras, un sistema de cuatro métricas normalizadas y filtrado por **Frente de Pareto** (`pareto_front`):
- **Armonía:** evalúa la pertenencia de las notas a la escala, la densidad de notas del acorde y el anclaje en posiciones rítmicas fuertes dentro del compás.
- **Coherencia:** mide la suavidad de los intervalos entre notas consecutivas.
- **Variedad:** analiza la diversidad de alturas y duraciones mediante medidas de entropía.
- **Expresividad:** valora el uso de *blue notes*, síncopas, silencios moderados y articulaciones.

#### 4. Director BDI (`DirectorBDI`)
Coordina la generación colaborativa mediante *Contract Net Protocol* (CNP) sobre el `MessageBus`. Mantiene creencias (historial, última nota, reputación de cada solista e incidentes de fraude), deseos (arco dramático de 6 frases y umbrales de calidad y honestidad) e intenciones activas por frase. Selecciona propuestas sobre el Frente de Pareto, penaliza comportamientos fraudulentos y ejecuta replanificaciones (`re-CFP`) excluyendo a los agentes infractores.

## Estructura del repositorio
```
coltrain/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py                  # CLI de generación y evaluación
│   ├── music/
│   │   ├── models.py            # Chord, NoteEvent, PhraseSpec, Phrase
│   │   ├── theory.py            # Escalas, acordes, preferencias por agente y progresiones
│   │   ├── environment.py       # BluesEnvironment (96 corcheas, 6 frases de 2 compases)
│   │   ├── midi_export.py       # Exportación MIDI multipista (acordes + solo)
│   │   └── visualizer.py        # Piano Roll coloreado por agente
│   ├── planning/
│   │   ├── mdp.py               # PhraseMDP con Value Iteration estándar
│   │   └── qlearning.py         # QLearningPlanner tabular (epsilon-greedy)
│   ├── agents/
│   |   ├── base.py              # BaseAgent, BaseSoloist
│   |   ├── baselines.py         # RandomAgent, ReactiveFormalAgent
│   |   ├── profiles.py          # FormalProfile, ExpressiveProfile
│   |   ├── soloist.py           # HybridSoloist (Reactive + Deliberative + Social)
│   │   ├── dishonest.py         # DishonestSoloist (pujas infladas y bait-and-switch)
│   |   ├── critic.py            # Restricciones duras + 4 métricas normalizadas
│   |   └── director.py          # DirectorBDI (arco dramático, reputación y re-CFP)
|   └── protocol/
|       ├── acl.py               # Performativos y mensajes FIPA-ACL serializados
|       ├── bus.py               # MessageBus con buzones por agente y trazas JSON
|       └── cnp.py               # Contract Net Protocol
├── experiments/
│   ├── metrics.py               # Evaluación de solos, agregación (media/std) y exportación CSV
│   ├── exp1_planning_vs_rl.py   # Exp 1: Random vs Reactive vs VI (g=0.1/0.95) vs Q-Learning
│   ├── exp2_cnp_reputation.py   # Exp 2: CNP honesto vs deshonesto sin/con verificación y reputación
│   ├── exp3_pareto_bdi.py       # Exp 3: Solistas individuales vs CNP fijo vs DirectorBDI + Pareto
│   └── exp4_game_theory.py      # Exp 4: Equilibrio de Nash vs Óptimo de Pareto en juego
└── output/                      # Artefactos generados (.mid, .png, .json, .csv)
```

## Instalación
### Requisitos previos
- Python 3 (se ha utilizado Python 3.15.3 en el desarrollo del proyecto).
- pip.
- Git.

### Configuración del entorno
Clona el repositorio y accede al directorio del proyecto:

```bash
git clone https://github.com/AlbertoNR98/ColTrain.git # git clone git@github.com:AlbertoNR98/ColTrain.git si se usa SSH
cd ColTrain
```

Crea y activa un entorno virtual:

```bash
python -m venv .venv
source .venv/bin/activate      # En Windows: .venv\Scripts\activate
```

Instala las dependencias:
```bash
pip install -r requirements.txt
```

## Guía de uso
ColTrain permite generar solos de blues de 12 compases utilizando tanto agentes individuales como negociación multiagente (`cnp` y `bdi`).

Cada ejecución devuelve una propuesta musical que es evaluada por el `CriticAgent` y exportada en los siguientes formatos:
- **Archivo MIDI (`.mid`):** contiene el acompañamiento armónico y el solo melódico generado.
- **Gráfico Piano Roll (`.png`):** representación visual de las notas y su distribución temporal.
- **Traza ACL (`.json`):** en modos `cnp` y `bdi`, registro cronológico completo de todos los mensajes intercambiados durante la negociación.

Los resultados se guardan en el directorio `output/`.

### Parámetros disponibles (`src.main`)
| Parámetro | Valor por defecto | Descripción |
| :--- | :--- | :--- |
| `--mode` | `formal_vi` | Estrategia del agente melódico (`random`, `reactive`, `formal_vi`, `expressive_vi`, `qlearning`, `cnp` o `bdi`). |
| `--progression` | `blues_C_standard` | Progresión armónica base del solo (`blues_C_standard`, `blues_C_turnaround`, `blues_A_minor`). |
| `--gamma` | `0.95` | Factor de descuento temporal para los planificadores MDP y Q-Learning. |
| `--bpm` | `110` | Tempo de reproducción en pulsaciones por minuto. |
| `--seed` | `42` | Semilla aleatoria para garantizar la reproducibilidad. |
| `--with-dishonest` | Desactivado | Añade un `DishonestSoloist` con engaño *bait-and-switch* (solo en `--mode bdi`). |
| `--output-dir` | `output` | Carpeta de destino donde se guardan el archivo MIDI y el Piano Roll. |

### Ejemplos de ejecución
```bash
# Agentes de referencia
python -m src.main --mode random --progression blues_C_standard --seed 42
python -m src.main --mode reactive --progression blues_C_standard --seed 42

# Solistas híbridos con planificación MDP Value Iteration
python -m src.main --mode formal_vi --gamma 0.95 --seed 42
python -m src.main --mode expressive_vi --gamma 0.95 --seed 42

# Aprendiz mediante refuerzo (Q-Learning)
python -m src.main --mode qlearning --gamma 0.95 --seed 42

# Negociación multiagente con Contract Net Protocol
python -m src.main --mode cnp --progression blues_C_standard --seed 42

# Sistema multiagente completo con DirectorBDI, Frente de Pareto y arco dramático
python -m src.main --mode bdi --progression blues_C_standard --seed 42

# DirectorBDI frente a un solista deshonesto (verificación, reputación y re-CFP)
python -m src.main --mode bdi --with-dishonest --progression blues_C_standard --seed 42
```

## Experimentos
Los experimentos evalúan de forma sistemática y reproducible los distintos componentes del sistema. Todas las ejecuciones utilizan el `CriticAgent` como evaluador determinista, agregan media y desviación típica sobre múltiples semillas en formato CSV, generan gráficas PNG y exportan un solo MIDI representativo (`seed=0`) por configuración.

### Experimento 1: Planificación (Value Iteration) vs. Aprendizaje (Q-Learning)
Compara cinco configuraciones sobre la progresión `blues_C_standard` utilizando el mismo perfil (`FormalProfile`) para analizar el efecto de planificar con horizonte futuro frente a estrategias miopes, así como el coste computacional del aprendizaje sin modelo frente a la planificación exacta:
1. **`Random`**: línea base aleatoria.
2. **`Reactive`**: reglas locales paso a paso sin planificación.
3. **`VI (g=0.10)`**: *Value Iteration* miope (factor de descuento bajo).
4. **`VI (g=0.95)`**: *Value Iteration* paciente (planificación con horizonte futuro).
5. **`Q-Learning`**: aprendizaje por refuerzo ($\gamma=0.95$, exploración $\varepsilon$-greedy).

#### Parámetros disponibles (`experiments.exp1_planning_vs_rl`)
| Parámetro | Valor por defecto | Descripción |
| :--- | :--- | :--- |
| `--seeds` | `30` | Número de semillas aleatorias ejecutadas por configuración para calcular media y desviación típica. |
| `--ql-episodes` | `1500` | Número de episodios de entrenamiento por frase para el agente `Q-Learning`. |
| `--output-dir` | `output` | Carpeta donde se guardan el CSV, las gráficas y los MIDIs de muestra. |
| `--no-midi` | Desactivado | Si se indica, omite la exportación de los archivos `.mid` representativos (`seed=0`). |

#### Ejemplos de ejecución
```bash
# Ejecución completa (30 semillas + exportación MIDI de muestra)
python -m experiments.exp1_planning_vs_rl --seeds 30

# Prueba rápida sin exportar archivos MIDI
python -m experiments.exp1_planning_vs_rl --seeds 5 --ql-episodes 500 --no-midi
```

### Experimento 2: Planificación (Value Iteration) vs. Aprendizaje (Q-Learning)
Evalúa la robustez del protocolo *Contract Net* ante un agente oportunista (`DishonestSoloist` con utilidad declarada inflada y engaño *bait-and-switch*) comparando tres escenarios sobre `blues_C_standard`:
1. `Honest_BDI`: solo solistas honestos (`Formal` y `Expresivo`) coordinados por `DirectorBDI`.
2. `Dishonest_NoVerif`: intrusión del solista deshonesto frente a un director ingenuo sin verificación ni reputación.
3. `Dishonest_WithVerif`: el mismo intruso frente a `DirectorBDI` completo (verificación, penalización de reputación, exclusión y `re-CFP`).

#### Parámetros disponibles (`experiments.exp2_cnp_reputation`)
| Parámetro | Valor por defecto | Descripción |
| :--- | :--- | :--- |
| `--seeds` | `30` | Número de semillas aleatorias ejecutadas por configuración para calcular media y desviación típica. |
| `--output-dir` | `output` | Carpeta donde se guardan el CSV, las gráficas y los MIDIs de muestra. |
| `--no-midi` | Desactivado | Si se indica, omite la exportación de los archivos `.mid` representativos (`seed=0`). |

#### Ejemplos de ejecución
```bash
# Ejecución completa (30 semillas + exportación MIDI de muestra)
python -m experiments.exp2_cnp_reputation --seeds 30

# Prueba rápida sin exportar archivos MIDI
python -m experiments.exp2_cnp_reputation --seeds 6 --no-midi
```

### Experimento 3: Frente de Pareto y Arco Dramático
Analiza el compromiso multiobjetivo (Armonía vs. Expresividad) y la necesidad de la coordinación BDI comparando cuatro configuraciones sobre `blues_C_standard`, midiendo la alineación con el arco dramático, el reparto de victorias y la tasa de alternancia entre solistas:
1. `Formal_Only`: solista formal actuando en solitario durante las 6 frases.
2. `Expressive_Only`: solista expresivo actuando en solitario durante las 6 frases.
3. `Fixed_Weighted_CNP`: negociación CNP con suma ponderada fija uniforme (`0.25` por métrica) y sin filtrado de Pareto.
4. `DirectorBDI_Pareto`: sistema multiagente completo con `DirectorBDI`, pesos dinámicos por frase (arco dramático) y selección sobre el Frente de Pareto.

#### Parámetros disponibles (`experiments.exp3_pareto_bdi`)
| Parámetro | Valor por defecto | Descripción |
| :--- | :--- | :--- |
| `--seeds` | `30` | Número de semillas aleatorias ejecutadas por configuración para calcular media y desviación típica. |
| `--output-dir` | `output` | Carpeta donde se guardan el CSV, las gráficas y los MIDIs de muestra. |
| `--no-midi` | Desactivado | Si se indica, omite la exportación de los archivos `.mid` representativos (`seed=0`). |

#### Ejemplos de ejecución
```bash
# Ejecución completa (30 semillas + exportación MIDI de muestra)
python -m experiments.exp3_pareto_bdi --seeds 30

# Prueba rápida sin exportar archivos MIDI
python -m experiments.exp3_pareto_bdi --seeds 6 --no-midi
```

### Experimento 4: Equilibrio de Nash vs. Óptimo de Pareto en Juego Repetido
Modela la interacción estratégica entre dos solistas que eligen entre **Cooperar** (`C`) (puja honesta con coste de esfuerzo) y **Defraudar** (`D`) (puja inflada sin esfuerzo) evaluando los 4 perfiles `(C, C)`, `(C, D)`, `(D, C)` y `(D, D)` bajo dos regímenes:
1. `NoRep_Unverified`: sin verificación ni reputación; reproduce un Dilema del Prisionero donde `(D, D)` es el Equilibrio de Nash egoísta y la calidad musical colapsa.
2. `Repeated_WithRep`: interacción repetida con verificación y reputación BDI; la penalización y exclusión futura convierten a `(C, C)` simultáneamente en Equilibrio de Nash y Óptimo de Pareto.

#### Parámetros disponibles (`experiments.exp3_pareto_bdi`)
| Parámetro | Valor por defecto | Descripción |
| :--- | :--- | :--- |
| `--seeds` | `30` | Número de semillas aleatorias ejecutadas por configuración para calcular media y desviación típica. |
| `--output-dir` | `output` | Carpeta donde se guardan el CSV, las gráficas y los MIDIs de muestra. |
| `--no-midi` | Desactivado | Si se indica, omite la exportación de los archivos `.mid` representativos (`seed=0`). |

#### Ejemplos de ejecución
```bash
# Ejecución completa (30 semillas + exportación MIDI de muestra)
python -m experiments.exp4_game_theory --seeds 30

# Prueba rápida sin exportar archivos MIDI
python -m experiments.exp4_game_theory --seeds 6 --no-midi
```

## Salida
Los archivos generados se almacenan en el directorio `output/`:
```text
output/ # NOTA: Estos archivos son de ejemplo y varían según la ejecución
├── solo_bdi_blues_C_standard_s42.mid
├── piano_roll_bdi_blues_C_standard_s42.png
├── trace_bdi_blues_C_standard_s42.json
├── exp1_summary.csv
├── exp1_comparison.png
├── exp1_ql_convergence.png
├── exp1_midis/
│   └── exp1_vi_g095_s0.mid
├── exp2_summary.csv
├── exp2_reputation_impact.png
├── exp2_midis/
│   └── exp2_dishonest_withverif_s0.mid
├── exp3_summary.csv
├── exp3_pareto_2d.png
├── exp3_dramatic_arc.png
├── exp3_midis/
│   └── exp3_directorbdi_pareto_s0.mid
├── exp4_summary.csv
├── exp4_nash_vs_pareto.png
└── exp4_midis/
    └── exp4_repeated_withrep_cc_s0.mid
```