# ColTrain

Sistema Multiagente (MAS) para la generación colaborativa de solos de blues de 12 compases, desarrollado como proyecto de la asignatura **Sistemas Virtuales y Razonamiento con Agentes Inteligentes (SVRAI)**, correspondiente al **Máster Universitario en Lógica, Computación e Inteligencia Artificial** de la Universidad de Sevilla.

El sistema combina conceptos de teoría musical con un enfoque multiagente, en el que distintos agentes colaboran para generar, proponer y evaluar frases melódicas, dando lugar a solos musicalmente coherentes y expresivos.

## Características principales
- **Entorno musical:** generación de solos sobre estructuras de blues de 12 compases, organizados en unidades rítmicas de corcheas.
- **Fundamentos de teoría musical:** representación y utilización de conceptos de armonía, escalas y relaciones entre acordes y melodías.
- **Arquitectura multiagente:** colaboración entre agentes especializados en la generación armónica, la composición melódica y la evaluación musical.

### Agentes del sistema
El sistema está compuesto por tres tipos de agente:

#### 1. Agente armónico
Genera una progresión de acordes que sirve como acompañamiento y establece el contexto armónico sobre el que se construye el solo.

#### 2. Agentes melódicos
Crean grases musicales de dos compases que, mediante su combinación, construyen el solo completo.

Se implementan dos estrategias de generación:
- ***Random***: selecciona notas y duraciones de manera aleatoria. Permite establecer una semilla (*seed*) para garantizar la reproducibilidad de los resultados.
- ***Reactive***: utiliza una estrategia reactiva sencilla, seleccionando las notas en función del contexto musical presente (acorde actual, modo armónico y última nota). No incorpora planificación a largo plazo.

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
│   └── agents/
│       ├── base.py              # BaseAgent, BaseSoloist
│       ├── baselines.py         # RandomAgent, ReactiveFormalAgent
│       └── critic.py            # Restricciones duras + 4 métricas normalizadas
├── experiments/                 # (TO-DO)
├── docs/                        # Memoria y figuras (TO-DO)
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

Cada ejecución devuelve una propuesta musical que es evaluada por el `CriticAgent`y exportada en los siguientes formatos:
- **Archivo MIDI (.mid):** contiene el acompañamiento armónico y el solo melódico generado.
- **Gráfico Piano Roll:** representación visual de las notas y su distribución temporal.

Los resultados se guardan en el directorio `output/`.

### Parámetros disponibles
| Parámetro | Descripción |
|-|-|
| `--mode` | Estrategia del agente melódico (*random* o *reactive*) |
| `--progression` | Progresión armónica que se utilizará como base del solo (*blues_C_standard*, *blues_C_turnaround*, *blues_A_minor*) |
| `--bpm` | Tempo de reproducción, en pulsaciones por minuto. |
| `--seed` | Semilla aleatoria para facilitar la reproducibilidad. |

### Ejemplos de ejecución
```bash
# Agente aleatorio
python -m src.main --mode random --progression blues_C_standard --seed 42

# Agente reactivo simple
python -m src.main --mode reactive --progression blues_C_standard --seed 42

# Otras progresiones disponibles: blues_C_turnaround, blues_A_minor
python -m src.main --mode reactive --progression blues_A_minor --bpm 95 --seed 7
```

### Salida
Los archivos generados se almacenan en el directorio `output/`:
```
output/
├── solo.mid
└── piano_roll.png
```