---
Título: "ColTrain: Sistema multiagente para la generación colaborativa de solos musicales mediante planificación y negociación"
Subtítulo: "Memoria de Proyecto — Síntesis, Verificación y Razonamiento de Agentes Inteligentes (SVRAI)"
Autor: "Alberto Naranjo Rodríguez"
Curso: "2026/27"
---

# 1. Introducción
## 1.1. Motivación y planteamiento del problema
En una sesión de improvisación musical en grupo, varios intérpretes construyen una interpretación conjunta sobre una base armónica compartida, sin necesidad de seguir una partitura que determine cada nota. Cada músico debe decidir qué tocar en función de lo que ha sonado anteriormente, de la estructura armónica de la pieza y del papel que desempeña su intervención dentro del conjunto.

Además, dado que es algo artístico y subjetivo, no existe una única medida que permita determinar si un solo es bueno. Una interpretación que respeta estrictamente las notas de los acordes puede resultar correcta desde el punto de vista armónico, pero también demasiado predecible y aburrida. Por el contrario, una melodía con mayor variedad rítmica, silencios y notas de tensión puede resultar más expresiva, aunque también corre el riesgo de perder estabilidad tonal si esas tensiones no se resuelven adecuadamente.

Esta combinación de decisiones individuales y objetivos compartidos hace que la improvisación de blues sea un escenario interesante para diseñar y evaluar **Sistemas multiagente (MAS)**. En particular, el blues de 12 compases ofrece tres características muy útiles para el estudio de este tipo de sistemas:

1. **Espacio de estados discreto y verificable:** La estructura de compases, acordes y corcheas permite representar la improvisación mediante un espacio de estados finito y manejable. Esto facilita implementar algoritmos clásicos de planificación, aprendizaje y coordinación (*Value Iteration*, *Q-Learning* tabular, *Contract Net*, BDI y matrices de pagos), además de permitir analizar y auditar las decisiones tomadas por cada agente.
2. **Conflicto natural de objetivos:** La estabilidad armónica y la expresividad no siempre conducen a las mismas decisiones. Utilizar perfiles estilísticos diferentes, uno más conservador y otro más expresivo, permite estudiar cómo se equilibran estas preferencias mediante el Frente de Pareto. También ofrece la posibilidad de analizar qué ocurre cuando alguno de los participantes adopta un comportamiento egoísta o deshonesto.
3. **Evaluación dual (cuantitativa y auditiva):** Cada ejecución proporciona métricas numéricas que permiten comparar distintas estrategias y repetir los experimentos con diferentes semillas. Además, el sistema genera archivos MIDI y representaciones visuales (*Piano Rolls*), que permiten escuchar y examinar las composiciones obtenidas. De esta forma, es posible contrastar los resultados cuantitativos con el resultado musical.

A partir de estas características se plantea ColTrain, un sistema multiagente en el que distintos solistas generan propuestas musicales y colaboran para construir una interpretación conjunta. Cada agente mantiene sus propios criterios de decisión, pero participa en un proceso de coordinación que tiene en cuenta tanto la calidad de las propuestas como los objetivos globales de la composición.

## 1.2. Objetivos y desarrollo del proyecto
El objetivo principal de **ColTrain** es diseñar, implementar y evaluar un sistema multiagente, desarrollado en Python, capaz de generar solos colaborativos de blues de 12 compases. El sistema busca combinar estabilidad armónica, coherencia melódica y variedad expresiva, teniendo en cuenta tanto las decisiones individuales de los agentes como la coordinación entre ellos. Para cumplir este propósito, se hará uso de distintas herramientas, paradigmas y arquitecturas mencionadas a lo largo del curso.

Se abordará el problema de forma progresiva, dividiendo el desarrollo en cuatro bloques. Esta planificación nos dará un progreso incremental, añadiendo funcionalidades al sistema a medida que se van consiguiendo los siguientes hitos:

1. **Modelado del entorno musical y evaluación.** En primer lugar, se implementa una representación simbólica del blues de 12 compases, que incluye: acordes, escalas, *blue notes*, progresiones armónicas, conducción de voces y articulación MIDI. Sobre este modelo del espacio de estados se desarrolla un evaluador independiente (`CriticAgent`), encargado de comprobar las restricciones musicales y calcular cuatro métricas: armonía, coherencia melódica, variedad y expresividad.
2. **Toma de decisiones individual.** A continuación, se desarrollan agentes solistas con una arquitectura híbrida por capas, capaces de planificar frases musicales completas mediante Procesos de Decisión de Márkov y *Value Iteration*. Su rendimiento se compara con el de agentes de referencia, como *Random* y *Reactive*, y con una estrategia de aprendizaje por refuerzo libre de modelo basada en *Q-Learning*.
3. **Coordinación, negociación y confianza entre agentes.** Una vez implementados los solistas, se incorpora un coordinador deliberativo (`DirectorBDI`) que organiza la selección de propuestas para cada frase mediante el protocolo *Contract Net* (CNP). La comunicación se realiza utilizando mensajes FIPA-ACL, mientras que los mecanismos de verificación y reputación se encargan de detectar y gestionar posibles comportamientos deshonestos.
4. **Optimización multiobjetivo y evaluación experimental.** Por último, se incorpora un mecanismo de selección basado en el Frente de Pareto, guiado por un arco dramático que permite organizar las intervenciones de los distintos perfiles a lo largo de la composición, regulando la alternancia de estilos. También se estudian los incentivos para cooperar mediante herramientas de Teoría de Juegos, comparando los equilibrios de Nash con las soluciones óptimas de Pareto. El sistema completo se evalúa mediante cuatro experimentos reproducibles, realizados sobre $N = 30$ semillas.

## 1.3. Estructura de la memoria
La memoria sigue una organización similar a la utilizada durante el desarrollo del proyecto, comenzando por el entorno musical y avanzando progresivamente hacia los mecanismos de decisión, coordinación y evaluación.

No se entrará demasiado en detalle en la explicación teórica de los conceptos vistos en la asignatura, con el fin de no alargar demasiado la memoria y enfocarla plenamente en las implementaciones y en los aspectos a conocer para valorar los resultados de los experimentos que se van a realizar.

La **Sección 2** introduce los fundamentos musicales del blues de 12 compases y describe la arquitectura general de ColTrain, incluyendo la organización de sus componentes y la especificación PEAS del entorno.

La **Sección 3** presenta los diferentes agentes implementados y explica cómo toman decisiones de forma individual. Se desarrollan la arquitectura híbrida, los modelos de decisión, los perfiles de recompensa y los mecanismos de planificación y aprendizaje mediante MDP, *Value Iteration* y *Q-Learning*.

La **Sección 4** se centra en la interacción entre agentes. En ella se describen el funcionamiento de `DirectorBDI`, la comunicación mediante FIPA-ACL, el protocolo *Contract Net* y los mecanismos de verificación y reputación.

La **Sección 5** aborda la selección de propuestas mediante el Frente de Pareto y su relación con el arco dramático de la composición. También se presenta el modelo de Teoría de Juegos utilizado para estudiar los comportamientos cooperativos y competitivos.

La **Sección 6** recoge la metodología experimental y los resultados obtenidos. Se describen los cuatro experimentos realizados y se analizan sus resultados mediante métricas numéricas y representaciones visuales.

La **Sección 7** presenta las conclusiones del trabajo, sus principales limitaciones y algunas posibles líneas de desarrollo futuro. 

La memoria termina en la **Sección 8** con la bibliografía, seguida de los anexos dedicados a las muestras MIDI y a la reproducibilidad de los experimentos.

# 2. Contexto musical y entorno de ColTrain
## 2.1. Fundamentos musicales del blues de 12 compases
Para comprender las decisiones de diseño de los agentes y las métricas utilizadas en su evaluación, conviene introducir los elementos musicales que forman parte del modelo de ColTrain. Su implementación se concentra principalmente en `src/music/theory.py`, `src/music/environment.py` y `src/music/midi_export.py`.

### Estructura armónica y división en frases
El blues de 12 compases es una forma cíclica organizada en torno a tres funciones armónicas principales: la **tónica** ($\text{I}^7$), que proporciona sensación de reposo; la **subdominante** ($\text{IV}^7$), que introduce movimiento y apertura; y la **dominante** ($\text{V}^7$), que genera la mayor tensión y crea la expectativa de volver a la tónica.

En ColTrain, cada compás de $4/4$ se discretiza en ocho corcheas, por lo que una vuelta completa de 12 compases consta de **96 posiciones temporales**. Para facilitar la planificación de los agentes sin perder de vista la forma global de la pieza, el sistema divide el solo en **seis frases de dos compases (16 corcheas por frase)**:

- **Frases 1 y 2 (compases 1–4):** apertura sobre la tónica ($\text{I}^7$), estableciendo el centro tonal.
- **Frases 3 y 4 (compases 5–8):** desplazamiento hacia la subdominante ($\text{IV}^7$) y retorno a la tónica ($\text{I}^7$).
- **Frase 5 (compases 9–10):** punto de máxima tensión armónica mediante el paso de la dominante ($\text{V}^7$) a la subdominante ($\text{IV}^7$), o bien la cadencia $\text{ii}^7 \rightarrow \text{V}^7$ en la variante *jazz*.
- **Frase 6 (compases 11–12):** resolución sobre la tónica ($\text{I}^7$), con opción de *turnaround* sobre la dominante ($\text{V}^7$) para enlazar con una nueva vuelta.

![Estructura temporal, armónica y narrativa del blues de 12 compases en ColTrain](figures/12bar_blues.png)

El módulo `theory.py` incluye cuatro progresiones predefinidas:

- `blues_C_standard`: progresión estándar en Do mayor, utilizada como referencia en toda la batería experimental.
- `blues_C_turnaround`: variante que incorpora un cambio rápido a `F7` en el segundo compás y un cierre en `G7`.
- `blues_C_jazz`: variante con cadencia `A7 -> Dm7 -> G7` previa a la resolución sobre la tónica. La progresión $\text{ii}^7$ - $\text{V}^7$ es ampliamente utilizada en el jazz.
- `blues_A_minor`: versión en tonalidad menor, basada en los acordes `Am7`, `Dm7` y `E7`.

### Acordes, escalas y vocabulario melódico
El sistema contempla acordes de séptima y novena (`dom7`, `min7`, `dom9` y `min9`), junto con nueve escalas propias del blues y el jazz (pentatónicas mayor y menor, escalas de blues mayor y menor, mixolidia, dórica, dominante *bebop*, `dorian_blues` y una escala híbrida de blues). A partir de este vocabulario se han definido dos perfiles con criterios y preferencias de estilo diferenciados:

- **Perfil Formal:** utiliza la escala mixolidia en el blues mayor y la dórica en el menor. Prioriza la estabilidad armónica, prestando especial atención a las notas del acorde y a las *guide tones* (tercera y séptima, que definen la cualidad y función armónica de cada compás).
- **Perfil Expresivo:** utiliza `dorian_blues` en el blues mayor y `blues_minor` en el menor. En el caso de `dorian_blues`, la escala se construye a partir de los grados:

$$1,\ 2,\ \flat 3,\ 4,\ \flat 5,\ 5,\ 6,\ \flat 7$$

Elegir esta escala para el blues mayor permite incorporar recursos característicos del género sin limitarse a la escala blues menor estricta: añade la segunda y la sexta mayor —que aportan notas de conexión naturales sobre $\text{IV}^7$ y $\text{V}^7$— y conserva las tres *blue notes* ($\flat 3$, $\flat 5$ y $\flat 7$).

Otra decisión relevante afecta a la disposición de los acordes del acompañamiento. En lugar de apilarlos siempre en estado fundamental, `build_chord` pliega las notas dentro de la octava `C3–C4` (MIDI `48..60`) y omite la quinta en los acordes de novena para evitar disposiciones demasiado densas. Este criterio de conducción de voces (*voice leading*) enlaza los cambios de acorde con suavidad y deja libre el registro reservado a los solistas (`C4–C6`, MIDI `60..84`).

### Expresividad y exportación MIDI
Aunque la generación de melodías y su evaluación por parte de `CriticAgent` operan en el plano discreto, `src/music/midi_export.py` genera archivos MIDI multipista (acompañamiento armónico y pista solista) aplicando tres recursos interpretativos:

- **Articulaciones mediante `pitchwheel`:** las notas etiquetadas como `bend` (determinadas *blue notes* y terceras menores sobre acordes dominantes) entran un semitono por debajo (`-4096`) y ascienden gradualmente hasta la afinación objetivo; las notas sostenidas etiquetadas como `vibrato` añaden una ligera oscilación periódica de afinación.
- **Control de la dinámica (*velocity*):** la intensidad evoluciona a lo largo de las seis frases (inicio contenido, crecimiento hacia el clímax en las frases 4 y 5 y descenso en el cierre), diferenciando además los acentos en tiempos fuertes (perfil Formal) frente a los contratiempos y *blue notes* (perfil Expresivo).

## 2.2. Arquitectura general del sistema
ColTrain está implementado en Python puro con dependencias mínimas (`numpy`, `mido` y `matplotlib`), y sigue una arquitectura modular que separa la lógica interna en cuatro capas bajo `src/`, orquestadas desde una capa superior de ejecución y experimentación (`src/main.py` y `experiments/`):

1. **Capa de entorno musical (`src/music/`):** concentra la teoría musical (`theory.py`), las estructuras de datos (`models.py`), el entorno discreto de 12 compases (`environment.py`), la exportación MIDI (`midi_export.py`) y la visualización mediante *Piano Rolls* (`visualizer.py`).
2. **Capa de planificación y aprendizaje (`src/planning/`):** reúne los algoritmos de decisión secuencial —el modelo MDP por frase con *Value Iteration* (`mdp.py`) y el aprendiz *Q-Learning* (`qlearning.py`)—, desacoplados de la lógica multiagente.
3. **Capa de comunicación (`src/protocol/`):** gestiona el intercambio de mensajes FIPA-ACL bajo la ontología `blues_12bar_v1` (`acl.py`), el bus de mensajería con registro automático de trazas JSON (`bus.py`) y el protocolo *Contract Net* (`cnp.py`).
4. **Capa de agentes y coordinación (`src/agents/`):** integra los agentes base (`baselines.py`), los perfiles de recompensa (`profiles.py`), los solistas híbridos (`soloist.py`), el agente deshonesto (`dishonest.py`), el evaluador (`critic.py`) y el coordinador deliberativo (`director.py`).

Por encima de estas cuatro capas, `src/main.py` ofrece la interfaz de línea de comandos para generar solos individuales, mientras que `experiments/` (`exp1..exp4.py` y `metrics.py`) automatiza la batería reproducible de experimentos, la agregación estadística y la generación de gráficas. La organización completa se muestra en siguiente figura:

![Arquitectura por capas de ColTrain](figures/architecture.png)

Esta separación permite desarrollar, probar y sustituir componentes de forma aislada. Por ejemplo, se podría cambiar el planificador de un solista sin alterar el protocolo de comunicación ni el entorno musical.

## 2.3. Especificación PEAS y propiedades del entorno
El comportamiento de los agentes se especifica mediante el marco **PEAS** (*Performance, Environment, Actuators, Sensors*) para los dos roles principales del sistema: los agentes solistas, responsables de proponer frases musicales, y el coordinador `DirectorBDI`, encargado de articular el solo completo.

| Componente PEAS | Agentes solistas | Coordinador (`DirectorBDI`) |
| - | - | - |
| **Performance (P)** | Recompensa acumulada según su perfil estilístico (`Formal` o `Expresivo`), cumplimiento de restricciones estructurales, tasa de adjudicación en el CNP y mantenimiento de reputación. | Alineación del solo con el arco dramático (`arc_score`), equilibrio entre las métricas de `CriticAgent`, alternancia de perfiles, detección de fraudes y eficiencia del tráfico ACL. |
| **Environment (E)** | Entorno discreto de blues (`BluesEnvironment`: 96 corcheas, seis frases y acordes por paso) y canal de comunicación compartido (`MessageBus`). | Progresión armónica completa, historial de frases aceptadas, conjunto de solistas participantes y registro dinámico de reputación. |
| **Actuators (A)** | Emisión de secuencias de eventos musicales (`pitch`, `HOLD` y `None`) con articulación y *velocity*; envío de mensajes ACL (`PROPOSE`, `REFUSE`, `INFORM`). | Envío de convocatorias (`CFP`), aceptación o rechazo (`ACCEPT_PROPOSAL`, `REJECT_PROPOSAL`), actualización de reputaciones, exclusión de infractores y ensamblaje del solo final. |
| **Sensors (S)** | Especificación de la frase recibida en el `CFP` (acordes por paso, tonalidad, rango MIDI y última nota previa) y notificaciones de adjudicación o rechazo. | Propuestas recibidas de los solistas, evaluaciones del `CriticAgent` (validez y vector de cuatro métricas) y estado acumulado de las reputaciones. |

### Propiedades del entorno
Las características de `BluesEnvironment` condicionan directamente las arquitecturas y algoritmos empleados:

- **Observabilidad:** es **parcial** para los solistas, que desconocen las políticas internas y las propuestas de sus competidores, por lo que necesitan mantener estado interno. En cambio, el `DirectorBDI` cuenta con observabilidad **total** sobre el proceso de coordinación (propuestas, auditorías realizadas por el agente crítico crítico e historial del solo).
- **Determinismo:** las transiciones musicales son **deterministas**: dada una acción y un estado, la nota y el siguiente paso quedan fijados. Sin embargo, desde el punto de vista individual de un solista, el proceso de negociación resulta **aparentemente estocástico**, al desconocer qué propondrán los demás participantes y quién ganará cada frase.
- **Secuencialidad:** cada nota elegida afecta a la continuidad melódica, los saltos interválicos y la resolución de tensiones posteriores, lo que justifica recurrir a planificación secuencial en lugar de limitarse a reglas locales.
- **Dinamismo y discretización:** el entorno es **estático** (el compás no avanza mientras los agentes deliberan) y **discreto** tanto en tiempo (16 pasos por frase) como en acciones (alturas MIDI en `[60, 84]`, `HOLD` y silencio).
- **Naturaleza multiagente:** es un entorno **mixto**, cooperativo respecto a la calidad global del solo y competitivo en la adjudicación de cada frase, incorporando además un plano adversarial cuando participan agentes deshonestos.

# 3. Agentes
TO-DO

# 4. Interacción entre agentes. *Contract Net*
TO-DO

# 5. Selección de propuestas. Frente de Pareto
TO-DO

# 6. Experimentos
TO-DO

# 7. Conclusiones
TO-DO

# 8. Bibliografía y anexos
TO-DO