# ColTrain

Sistema Multiagente (MAS) para la generación colaborativa de solos de blues de 12 compases, desarrollado como proyecto de la asignatura **Sistemas Virtuales y Razonamiento con Agentes Inteligentes (SVRAI)**, correspondiente al **Máster Universitario en Lógica, Computación e Inteligencia Artificial** de la Universidad de Sevilla.

El sistema combina conceptos de teoría musical con un enfoque multiagente, en el que distintos agentes colaboran para generar, proponer y evaluar frases melódicas, dando lugar a solos musicalmente coherentes y expresivos.

## Características principales
- **Entorno musical:** generación de solos sobre estructuras de blues de 12 compases, organizados en unidades rítmicas de corcheas.
- **Fundamentos de teoría musical:** representación y utilización de conceptos de armonía, escalas y relaciones entre acordes y melodías.
- **Arquitectura multiagente:** colaboración entre agentes especializados en el contexto armónico, la composición melódica (reactiva, deliberativa y por aprendizaje), la comunicación estructurada (ACL y Contract Net Protocol) y la evaluación musical.

### Agentes del sistema
El sistema está compuesto por tres tipos de agente:

#### 1. Agente armónico
Genera una progresión de acordes que sirve como acompañamiento y establece el contexto armónico sobre el que se construye el solo.

#### 2. Agentes melódicos
Crean grases musicales de dos compases que, mediante su combinación, construyen el solo completo.

Se implementan dos estrategias de generación:
- ***Random***: selecciona notas y duraciones de manera aleatoria. Permite establecer una semilla (*seed*) para garantizar la reproducibilidad de los resultados.
- ***Reactive***: utiliza una estrategia reactiva sencilla, seleccionando las notas en función del contexto musical presente (acorde actual, modo armónico y última nota). No incorpora planificación a largo plazo.
- **Solistas híbridos con planificación MDP (*Value Iteration*)** (`formal_vi` y `expressive_vi`): siguen una arquitectura en tres capas (Reactiva, Deliberativa y Social) y resuelven un Proceso de Decisión de Markov mediante *Value Iteration* estándar:
  - ***Formal*** (`formal_vi`): prioriza la estabilidad armónica, notas del acorde en tiempos fuertes, pulso regular y contornos melódicos suaves.
  - ***Expresivo*** (`expressive_vi`): prioriza *blue notes*, síncopas, silencios de fraseo, articulaciones (*bend* y *vibrato*) y arcos melódicos amplios.
- **Aprendiz por refuerzo (*Q-Learning*)** (`qlearning`): solista híbrido cuya capa deliberativa aprende a improvisar por prueba y error mediante *Q-Learning* tabular con exploración $\varepsilon$-greedy, sin conocer de antemano el modelo del entorno.
- **Colaboración** entre agentes especializados en el contexto armónico, la composición melódica (reactiva, deliberativa y por aprendizaje), la comunicación estructurada (ACL y Contract Net Protocol) y la evaluación musical.

#### 3. Agente crítico
Evalúa las propuestas melódicas generadas por los agentes mediante un sistema de métricas ponderadas, agrupadas en cuatro dimensiones:
- **Armonía:** Evalúa la pertenencia de las notas a la escala y la presencia de notas del acorde en posiciones rítmicas fuertes dentro del compás.
- **Coherencia:** Mide la suavidad de los intervalos entre notas consecutivas.
- **Variedad:** Analiza la diversidad de alturas y duraciones mediante medidas de entropía.
- **Expresividad:** Valora el uso de *blue notes*, síncopas, silencios moderados y articulaciones.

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
│   |   └── critic.py            # Restricciones duras + 4 métricas normalizadas
|   └── protocol/
|       ├── acl.py               # Performativos y mensajes FIPA-ACL serializados
|       ├── bus.py               # MessageBus con buzones por agente y trazas JSON
|       └── cnp.py               # Contract Net Protocol
├── experiments/
│   ├── metrics.py               # Evaluación de solos, agregación (media/std) y exportación CSV
│   └── exp1_planning_vs_rl.py   # Exp 1: Random vs Reactive vs VI (g=0.1/0.95) vs Q-Learning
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
ColTrain permite generar solos de blues de 12 compases utilizando las estrategias melódicas disponibles.

Cada ejecución devuelve una propuesta musical que es evaluada por el `CriticAgent` y exportada en los siguientes formatos:
- **Archivo MIDI (`.mid`):** contiene el acompañamiento armónico y el solo melódico generado.
- **Gráfico Piano Roll (`.png`):** representación visual de las notas y su distribución temporal.
- **Traza ACL (`.json`):** en modo `cnp`, registro cronológico completo de todos los mensajes intercambiados durante la negociación.

Los resultados se guardan en el directorio `output/`.

### Parámetros disponibles (`src.main`)
| Parámetro | Valor por defecto | Descripción |
| :--- | :--- | :--- |
| `--mode` | `formal_vi` | Estrategia del agente melódico (`random`, `reactive`, `formal_vi`, `expressive_vi`, `qlearning` o `cnp`). |
| `--progression` | `blues_C_standard` | Progresión armónica base del solo (`blues_C_standard`, `blues_C_turnaround`, `blues_A_minor`). |
| `--gamma` | `0.95` | Factor de descuento temporal para los planificadores MDP y Q-Learning. |
| `--bpm` | `110` | Tempo de reproducción en pulsaciones por minuto. |
| `--seed` | `42` | Semilla aleatoria para garantizar la reproducibilidad. |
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

## Salida
Los archivos generados se almacenan en el directorio `output/`:
```text
output/ # NOTA: Estos archivos son de ejemplo y varían según la ejecución
├── solo_formal_vi_blues_C_standard_s42.mid
├── piano_roll_formal_vi_blues_C_standard_s42.png
├── exp1_summary.csv
├── exp1_comparison.png
├── exp1_ql_convergence.png
└── exp1_midis/
    └── exp1_vi_g095_s0.mid
```