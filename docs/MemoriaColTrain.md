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
| :-: | :-: | :-: |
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

# 3. Taxonomía de agentes y toma de decisiones individual
## 3.1. Mapa completo de agentes en ColTrain
Aunque los experimentos se centran en comparar determinadas configuraciones de solistas, ColTrain cuenta con un conjunto más amplio de agentes, cada uno con una responsabilidad específica dentro del sistema. Esta variedad permite representar distintos enfoques de toma de decisiones y estudiar cómo interactúan entre sí.

Las clases implementadas en `src/agents/` incluyen desde agentes sencillos basados en reglas o decisiones aleatorias hasta agentes híbridos, deliberativos y adversariales. También se incluyen componentes especializados en la evaluación musical y la coordinación del conjunto.

La siguiente tabla resume los agentes implementados, su función dentro del proyecto y los mecanismos que utilizan para tomar decisiones.

| Clase (archivo) | Tipo de agente | Función en ColTrain | Mecanismo de decisión | Participación |
| :-: | :-: | :-: | :-: | :-: |
| `RandomAgent` (`baselines.py`) | Aleatorio (sin modelo) | Referencia de rendimiento básico. | Selección aleatoria de alturas, duraciones y silencios dentro del rango MIDI permitido | Exp. 1 y CLI (`random`) |
| `ReactiveFormalAgent` (`baselines.py`) | Reactivo simple | Referencia basada en reglas musicales locales | Reglas `IF-THEN` que seleccionan notas del acorde y movimientos por grados conjuntos, sin considerar un horizonte futuro | Exp. 1 y CLI (`reactive`) |
| `HybridSoloist` — Formal (`soloist.py`) | Híbrido de tres capas (basado en utilidad y MDP) | Solista orientado a la estabilidad armónica | Planificación mediante `PhraseMDP` y *Value Iteration*, utilizando `FormalProfile` y la protección de `ReactiveLayer` | Exp. 1–4 y CLI (`formal_vi`, `cnp`, `bdi`) |
| `HybridSoloist` — Expresivo (`soloist.py`) | Híbrido de tres capas (basado en utilidad y MDP) | Solista orientado a la expresividad | Planificación mediante `PhraseMDP` y *Value Iteration*, utilizando `ExpressiveProfile` y la protección de `ReactiveLayer` | Exp. 2–4 y CLI (`expressive_vi`, `cnp`, `bdi`) |
| `HybridSoloist` — Q-Learning (`soloist.py`) | Híbrido de tres capas (aprendizaje libre de modelo) | Comparación entre planificación exacta y aprendizaje por refuerzo | `QLearningPlanner`, basado en *Q-Learning* tabular y una política $\varepsilon$-greedy, con 1500 episodios de entrenamiento por frase | Exp. 1 y CLI (`qlearning`) |
| `DishonestSoloist` (`dishonest.py`) | Estratégico y adversarial | Evaluación de la robustez del sistema frente a propuestas engañosas | Estrategia *bait-and-switch*: anuncia una utilidad elevada (`claimed_utility = 0.97`), pero entrega frases triviales de bajo esfuerzo | Exp. 2, Exp. 4 y CLI (`--with-dishonest`) |
| `CriticAgent` (`critic.py`) | Evaluador independiente | Comprobación de restricciones y evaluación musical. | Verificación de restricciones estructurales (`valid_rate`), cálculo de cuatro métricas en el intervalo $[0,1]$ y determinación del Frente de Pareto | Transversal a todo el sistema |
| `DirectorBDI` (`director.py`) | Deliberativo BDI | Coordinación de la composición completa | Gestión de creencias, deseos e intenciones, junto con la adjudicación de propuestas mediante CNP | Exp. 2–4 y CLI (`bdi`) |

No todos estos agentes participan directamente en la generación de melodías, pero cada uno cumple una función necesaria para evaluar el comportamiento del sistema. Por ejemplo, `RandomAgent` y `ReactiveFormalAgent` sirven como referencias para comprobar qué mejoras aporta la planificación frente a una estrategia aleatoria o basada únicamente en reglas locales. Por otro lado, `CriticAgent` permite separar la evaluación musical de las preferencias de cada solista. De esta forma, los agentes no dependen de su propia función de recompensa para determinar si una propuesta cumple las restricciones del sistema o qué calidad musical presenta. Finalmente, `DirectorBDI` y `DishonestSoloist` permiten estudiar aspectos que van más allá de la generación individual de notas, como la coordinación, la negociación y la confianza entre participantes.

## 3.2. Arquitectura híbrida en tres capas (`HybridSoloist`)
Los solistas principales de ColTrain utilizan una arquitectura híbrida que combina diferentes mecanismos de decisión. Su implementación se encuentra en `src/agents/soloist.py` y se organiza en tres capas: reactiva, deliberativa y social.

La finalidad de esta separación es distinguir las responsabilidades de cada componente. Mientras que la capa deliberativa se encarga de generar las propuestas musicales, las otras dos permiten comprobar su validez y gestionar la participación del agente en los procesos de negociación.

Las tres capas se organizan de la siguiente manera:

1. **Capa reactiva (`ReactiveLayer`).** Es la capa con mayor prioridad y se encarga de comprobar que las propuestas cumplen las condiciones estructurales del entorno antes de ser emitidas. Actúa como un filtro de seguridad de coste lineal $O(n)$, donde $n$ representa el número de eventos de la frase. Entre sus comprobaciones se encuentran que la frase tenga exactamente 16 posiciones, que las alturas MIDI estén dentro del intervalo permitido (`[60, 84]`) y que exista un número mínimo de notas sonoras. De esta manera, se evita que una propuesta incumpla las condiciones básicas del entorno, incluso cuando procede de una estrategia que introduce exploración aleatoria. En las configuraciones evaluadas, esta capa permite mantener una tasa de validez estructural del $100\,\%$ para los solistas híbridos.

2. **Capa deliberativa (`DeliberativeLayer`).** Contiene el mecanismo encargado de construir las frases musicales. Su implementación permite utilizar diferentes estrategias de decisión sin modificar el resto de la arquitectura. En concreto, admite planificación basada en un modelo conocido del entorno mediante `PhraseMDP` y *Value Iteration*, así como aprendizaje por refuerzo libre de modelo mediante `QLearningPlanner`. También permite generar varias frases candidatas mediante exploración $\varepsilon$-greedy, lo que resulta especialmente útil cuando el agente participa en un proceso de negociación.

3. **Capa social (`SocialLayer`).** Gestiona la participación del solista en los procesos de comunicación y negociación con otros agentes. Entre sus responsabilidades se encuentra comprobar si el agente puede participar en una convocatoria según el modo musical solicitado (`major_blues` o `minor_blues`). Si no dispone de soporte para ese modo, puede responder con un mensaje `REFUSE`. Cuando participa, esta capa prepara las propuestas musicales y las envía mediante mensajes `PROPOSE`, incluyendo tanto las frases candidatas como su utilidad estimada (`claimed_utility`).

La relación entre estas tres capas se muestra en la figura que se muestra a continuación:

![Arquitectura híbrida en tres capas de HybridSoloist](figures/hybrid_soloist.png)

Esta organización permite que los mecanismos de decisión evolucionen de forma independiente. Por ejemplo, es posible sustituir el planificador basado en *Value Iteration* por uno basado en *Q-Learning* sin necesidad de modificar el filtro estructural o la lógica de comunicación del solista.

## 3.3. Planificación exacta mediante MDP (`PhraseMDP`)
Uno de los mecanismos principales utilizados por los solistas es la planificación mediante Procesos de Decisión de Márkov (MDP). Su implementación se encuentra en `src/planning/mdp.py`, donde cada frase de dos compases se modela como un problema de decisión secuencial de horizonte finito.

El modelo se define mediante la tupla:

$$\langle S, A, P, R, \gamma \rangle$$

donde $S$ representa el conjunto de estados, $A$ el conjunto de acciones, $P$ la función de transición, $R$ la función de recompensa y $\gamma$ el factor de descuento.

Los elementos del modelo son los siguientes:

- **Estados ($S$).** Cada estado se representa mediante la tupla:

  $$s = (\text{step},\ \text{last\_pitch},\ \text{is\_sounding})$$

  El campo `step` indica la posición actual dentro de la frase y toma valores entre 0 y 15. `last_pitch` almacena la última altura MIDI utilizada, o `None` si todavía no se ha emitido ninguna nota. Por último, `is_sounding` indica si existe una nota activa que pueda prolongarse. Esta representación mantiene la información necesaria para evaluar aspectos como los saltos interválicos, la continuidad melódica y la posibilidad de mantener una nota entre distintas posiciones temporales.

- **Acciones ($A$).** En cada posición el agente puede elegir entre emitir una nueva altura MIDI dentro del intervalo `[60, 84]`, mantener la nota anterior mediante la acción `HOLD` o introducir un silencio mediante `None`. La acción `HOLD` únicamente está disponible cuando `is_sounding` es `True`, ya que no tendría sentido prolongar una nota si no existe ninguna nota activa.

- **Transiciones ($P$).** Las transiciones del modelo son deterministas. Cada acción hace avanzar el entorno a la siguiente posición temporal y actualiza los campos `last_pitch` e `is_sounding` según corresponda.

- **Recompensa ($R$) y factor de descuento ($\gamma$).** La recompensa inmediata depende del perfil estilístico utilizado por el agente, ya sea `FormalProfile` o `ExpressiveProfile`. El factor de descuento determina la importancia relativa de las recompensas futuras frente a las inmediatas. Su valor influye, por tanto, en la forma en que el planificador considera las consecuencias de cada decisión a lo largo de la frase.

Una vez definido el modelo, se calcula la función de valor óptima mediante el algoritmo *Value Iteration*. Este procedimiento aplica repetidamente la ecuación de optimalidad de Bellman hasta alcanzar el criterio de convergencia establecido:

$$V_{k+1}(s) = \max_{a \in A(s)} \left[ R(s,a) + \gamma V_k(s') \right]$$

En esta expresión, $s'$ es el estado al que se llega después de ejecutar la acción $a$ desde el estado $s$. El algoritmo compara las recompensas esperadas de las distintas acciones y actualiza el valor de cada estado en función de la mejor alternativa disponible.

Como el problema tiene un horizonte finito de 16 posiciones (corcheas que componen una frase), el estado también contiene la posición temporal. De esta forma, las decisiones pueden tener en cuenta cuánto queda de frase y adaptar la elección de notas al contexto musical.

Una vez calculada la función de valor, se obtiene la política óptima $\pi^*$, que determina qué acción debe ejecutarse en cada estado. Al tratarse de un modelo determinista, la aplicación de esta política permite generar de forma reproducible una frase para un estado inicial y un perfil de recompensa determinados.

Sin embargo, durante los procesos de negociación puede resultar conveniente presentar varias alternativas al coordinador, en lugar de ofrecer siempre la misma frase óptima. Para ello, el método `generate_candidates` utiliza una política $\varepsilon$-greedy basada en los valores de acción:

$$Q^*(s,a) = R(s,a) + \gamma V^*(s')$$

La primera candidata se genera utilizando la política óptima, sin introducir exploración ($\varepsilon = 0$). Las siguientes pueden incorporar variaciones controladas mediante exploración, permitiendo al solista presentar propuestas diferentes sin abandonar por completo los criterios de su perfil musical.

## 3.4. Perfiles de recompensa musicales (`profiles.py`)
Aunque los solistas pueden utilizar el mismo algoritmo de planificación, su comportamiento depende principalmente de la función de recompensa que emplean. Esta separación permite modificar los criterios musicales de cada agente sin tener que cambiar el funcionamiento del planificador.

La implementación de estos criterios se encuentra en `src/agents/profiles.py`, donde se definen dos perfiles principales: `FormalProfile` y `ExpressiveProfile`.

Ambos comparten algunos elementos, como los contornos melódicos diferenciados por frase y las plantillas rítmicas adaptadas a las distintas secciones del blues. Estos elementos ayudan a evitar que el agente repita continuamente el mismo patrón durante los 12 compases. Sin embargo, los dos perfiles asignan recompensas diferentes a las características musicales de cada propuesta.

### `FormalProfile`
Este perfil prioriza la estabilidad armónica y la continuidad melódica. Para ello:

- Otorga recompensas elevadas a las notas pertenecientes al acorde y a las *guide tones*, especialmente la tercera y la séptima.
- Favorece los movimientos por grados conjuntos, principalmente intervalos de entre uno y tres semitonos.
- Refuerza el uso de notas en los tiempos fuertes del compás.
- Premia los cierres cadenciales que proporcionan una resolución estable al final de cada frase.
- Penaliza el exceso de cromatismos sin resolver, los saltos interválicos bruscos y una fragmentación rítmica excesiva.

El resultado buscado es una melodía relativamente estable, en la que las notas mantienen una relación clara con los acordes del acompañamiento.

### `ExpressiveProfile`
Este perfil está orientado a reproducir algunos de los recursos melódicos y rítmicos característicos del blues. Sus principales criterios son:

- Premia el uso de *blue notes*, especialmente la tercera menor ($\flat 3$), la quinta disminuida ($\flat 5$) y la séptima menor ($\flat 7$).
- Favorece la resolución de la quinta disminuida, evitando que las notas de tensión queden sin continuidad musical.
- Incentiva la entrada mediante la tercera menor sobre determinados acordes dominantes.
- Da mayor importancia a las síncopas y a los acentos en contratiempo.
- Valora el uso de silencios como recurso para separar y dar respiración a las frases.
- Identifica notas que pueden utilizarse con articulaciones `bend` y `vibrato`, además de aplicar patrones de dinámica más contrastados mediante *velocity*.

La diferencia entre ambos perfiles hace que, ante una misma progresión armónica, los solistas puedan generar propuestas con características distintas. Mientras que el Formal busca una mayor estabilidad y consonancia, el Expresivo introduce más recursos de tensión, variación rítmica y articulación.

Esta diferencia también afecta a las métricas utilizadas por `CriticAgent`. Las decisiones que favorecen la estabilidad armónica no siempre coinciden con las que aumentan la expresividad, por lo que aparece un compromiso entre ambos objetivos. Precisamente este tipo de situaciones permite estudiar la existencia de soluciones no dominadas y construir el Frente de Pareto que se analizará en las Secciones 5 y 6.

## 3.5. Aprendizaje por refuerzo libre de modelo (`QLearningPlanner`)
Además de la planificación basada en un modelo conocido del entorno, ColTrain incorpora una alternativa basada en el aprendizaje por refuerzo. Su objetivo es comparar el comportamiento de un agente que calcula una política mediante *Value Iteration* con otro que aprende a tomar decisiones a partir de la experiencia.

Esta segunda estrategia se implementa en `src/planning/qlearning.py` mediante un planificador basado en *Q-Learning*.

A diferencia de `PhraseMDP`, el algoritmo de *Q-Learning* no necesita conocer previamente la función de transición del entorno ni disponer de una descripción explícita de la función de recompensa. En su lugar, aprende una tabla $Q(s,a)$ a partir de las interacciones con el entorno, utilizando las recompensas observadas después de ejecutar cada acción.

La actualización de la tabla sigue la regla habitual de *Q-Learning*:

$$Q(s,a) \leftarrow Q(s,a) + \alpha \left[ r + \gamma \max_{a'} Q(s',a') - Q(s,a) \right]$$

En esta expresión:

- $\alpha$ es la tasa de aprendizaje, que determina cuánto influye la nueva experiencia en el valor almacenado.
- $r$ es la recompensa obtenida tras ejecutar la acción.
- $\gamma$ es el factor de descuento.
- $s'$ representa el estado siguiente.
- $\max_{a'} Q(s',a')$ corresponde al mayor valor estimado entre las acciones disponibles en el nuevo estado.

Durante el entrenamiento, el agente ejecuta episodios completos sobre la frase y actualiza progresivamente los valores de su tabla. En el Experimento 1 se utilizan 1500 episodios de entrenamiento por frase.

Para decidir qué acción ejecutar en cada momento se emplea una política $\varepsilon$-greedy con decaimiento progresivo. Al principio del entrenamiento, el agente explora con mayor frecuencia para conocer las consecuencias de distintas acciones. Conforme avanza el proceso, reduce gradualmente esa exploración y aprovecha en mayor medida los valores aprendidos.

El sistema también registra la recompensa acumulada en cada episodio, lo que permite representar la evolución del aprendizaje y analizar si el agente llega a estabilizar su comportamiento.

Una vez finalizado el entrenamiento, se obtiene la política a partir de la tabla $Q$ aprendida. La frase generada pasa después por la `ReactiveLayer`, igual que ocurre con los solistas que utilizan planificación mediante *Value Iteration*, antes de ser evaluada por el sistema.

La comparación entre ambos algoritmos permite estudiar dos formas diferentes de resolver el mismo problema. Por una parte, *Value Iteration* utiliza un modelo conocido de las transiciones y de las recompensas para calcular directamente una política óptima. Por otra, *Q-Learning* aprende a partir de la experiencia sin necesitar ese modelo previo.

En un entorno pequeño y completamente definido como el de ColTrain, la planificación exacta ofrece una referencia clara del comportamiento óptimo según la función de recompensa utilizada. *Q-Learning*, en cambio, permite estudiar hasta qué punto es posible aproximarse a ese comportamiento mediante aprendizaje por interacción, así como el coste computacional y la variabilidad asociados al entrenamiento.

# 4. Capa multiagente: coordinación BDI, comunicación y reputación
## 4.1. Arquitectura deliberativa del coordinador (`DirectorBDI`)
Mientras que los solistas se encargan de generar cada frase siguiendo sus propios criterios musicales, construir un solo completo y coherente requiere tener en cuenta la evolución de la interpretación en su conjunto. En ColTrain, esta tarea corresponde a `DirectorBDI` (`src/agents/director.py`), implementado siguiendo la arquitectura deliberativa **BDI** (*Beliefs–Desires–Intentions*).

Esta arquitectura organiza el estado interno del coordinador en tres elementos:

- **Creencias (`DirectorBeliefs`):** contienen la información que el director mantiene sobre el estado de la interpretación y los agentes participantes. Entre otros datos, almacenan la progresión armónica, la última altura MIDI interpretada (`prev_pitch`), el historial de frases aceptadas, el número de adjudicaciones de cada solista (`win_counts`), las soluciones del Frente de Pareto, los incidentes de fraude (`fraud_events`), el número de replanificaciones (`replan_count`) y la reputación de cada agente, inicializada en $1{,}00$ dentro del intervalo $[0,1]$.

- **Deseos (`DirectorDesires`):** representan los objetivos que debe cumplir el solo. Incluyen el arco dramático, definido mediante seis vectores de pesos que se explicarán en la Sección 5.1, y varios parámetros relacionados con la calidad y la confianza. Entre ellos se encuentran la utilidad mínima aceptable (`min_quality_threshold = 0.45`), la reputación mínima necesaria para participar (`min_reputation_threshold = 0.40`), la diferencia máxima permitida entre la utilidad declarada y la obtenida en la evaluación (`fraud_gap_threshold = 0.25`), así como las variaciones de reputación por fraude (`reputation_penalty = 0.40`) y por una entrega honesta (`reputation_reward = 0.05`).

- **Intenciones (`DirectorIntention`):** representan las decisiones concretas que el director se compromete a ejecutar. Cada intención está asociada a una frase (`phrase_id`) e incluye los pesos musicales que se utilizarán para evaluarla, los solistas que pueden participar después de aplicar el filtro de reputación y el número de intento. Este último permite distinguir entre la convocatoria inicial (`attempt = 1`) y las posibles replanificaciones (`attempt >= 2`).

Para cada frase, el director consulta su estado interno mediante `deliberate()`, selecciona los agentes que pueden participar e inicia una negociación. Una vez recibidas las propuestas, evalúa las candidatas, decide a quién adjudicar la frase y actualiza sus creencias antes de continuar.

El coordinador también incorpora un mecanismo de reconsideración limitado a dos replanificaciones (`max_replans = 2`). Si una propuesta incumple alguna restricción o no alcanza los niveles mínimos de calidad y honestidad establecidos, el director puede excluir al agente responsable y lanzar una nueva convocatoria (*re-CFP*). De esta forma, las decisiones no quedan fijadas de antemano, sino que pueden revisarse cuando la información obtenida durante la ejecución lo justifica.

## 4.2. Comunicación FIPA-ACL y ontología `blues_12bar_v1`
La comunicación entre el director y los solistas se realiza mediante mensajes estructurados basados en el estándar **FIPA-ACL**, implementados en `src/protocol/acl.py` y `src/protocol/bus.py`. Esta solución evita que los agentes dependan directamente de los métodos internos de otros objetos y permite mantener separadas sus responsabilidades.

Cada mensaje (`ACLMessage`) contiene los siguientes campos: el acto comunicativo o performativo (`Performative`), el emisor (`sender`), el destinatario (`receiver`), un identificador de conversación (`conversation_id`), el contenido (`content`), el protocolo utilizado (`contract-net`) y la ontología compartida (`blues_12bar_v1`), además de una marca temporal.

Los performativos implementados cubren las distintas etapas de la negociación:

- `CFP` (*Call for Proposals*): el director solicita propuestas para una frase concreta. El mensaje incluye su especificación (`PhraseSpec`), el número de candidatas que se esperan y los pesos de evaluación correspondientes.
- `PROPOSE` y `REFUSE`: los solistas responden presentando sus candidatas y la utilidad estimada (`claimed_utility`), o rechazan la convocatoria cuando no pueden trabajar con el modo musical solicitado.
- `ACCEPT_PROPOSAL` y `REJECT_PROPOSAL`: el director comunica la adjudicación de la frase al agente seleccionado y notifica el rechazo al resto.
- `INFORM` y `FAILURE`: permiten confirmar la entrega de la frase o comunicar que se ha producido algún problema durante su ejecución.

Todos estos intercambios pasan por un buzón central en memoria (`MessageBus`), que se encarga de registrar los agentes, distribuir los mensajes mediante `broadcast` y recuperar aquellos que cumplen los filtros de destinatario, performativo e identificador de conversación.

Además, `MessageBus.export_trace()` permite guardar automáticamente los intercambios en archivos JSON (`trace_*.json`). Estas trazas facilitan la depuración del sistema y permiten analizar posteriormente las conversaciones entre agentes, así como contabilizar el número de mensajes intercambiados durante los experimentos.

La utilización de una ontología común (`blues_12bar_v1`) permite que todos los participantes trabajen con las mismas estructuras de datos y den el mismo significado a conceptos como `PhraseSpec`, `Phrase`, las métricas musicales o las utilidades declaradas. De este modo, es posible incorporar nuevos solistas o agentes con comportamientos diferentes sin tener que modificar el sistema de comunicación.

## 4.3. *Contract Net Protocol* frente a mecanismos de subasta
La asignación de cada frase se realiza mediante el protocolo ***Contract Net*** (CNP), implementado en `src/protocol/cnp.py`. Su funcionamiento se divide en cuatro fases:

1. **Convocatoria:** el director difunde un mensaje `CFP` solicitando propuestas a los solistas disponibles.
2. **Presentación de propuestas:** los agentes responden mediante `PROPOSE` o `REFUSE`, según puedan participar o no.
3. **Adjudicación:** el director evalúa las propuestas y comunica su decisión mediante `ACCEPT_PROPOSAL` y `REJECT_PROPOSAL`.
4. **Entrega:** el agente seleccionado entrega la frase y confirma la operación mediante `INFORM`.

En una ejecución estándar con dos solistas honestos, cada frase genera siete mensajes ACL: dos convocatorias, dos propuestas, una aceptación, un rechazo y una confirmación de entrega. Por tanto, completar los doce compases requiere un total de 42 mensajes.

Se ha elegido este protocolo frente a otros mecanismos de subasta porque se adapta mejor a las características del problema:

- **Evaluación de propuestas multidimensional:** en una subasta convencional, los participantes suelen competir mediante una única oferta numérica. En ColTrain, sin embargo, cada propuesta es una frase musical que debe evaluarse atendiendo a cuatro criterios: armonía, coherencia, variedad y expresividad. Además, la importancia relativa de cada criterio depende del momento de la interpretación.

- **Posibilidad de rechazar una convocatoria:** mediante `REFUSE`, un solista puede indicar que no está preparado para trabajar con un determinado modo musical. También puede presentar varias frases candidatas, lo que ofrece más posibilidades que una subasta basada exclusivamente en una puja.

- **Separación entre negociación y selección:** `ContractNetProtocol` permite definir una función externa `ProposalSelector` para decidir qué propuesta resulta más adecuada. Esto facilita comparar distintos criterios de adjudicación sin modificar el funcionamiento del protocolo. En los experimentos se aprovecha esta posibilidad para estudiar un selector que confía en la utilidad declarada, otro basado en una suma ponderada fija y el selector verificado de `DirectorBDI`, que utiliza el Frente de Pareto.

Por tanto, el CNP proporciona el mecanismo de comunicación y negociación, mientras que el criterio musical utilizado para seleccionar al ganador queda definido de forma independiente.

## 4.4. Separación entre CNP y capa de verificación y reputación
Aunque el protocolo CNP permite coordinar a los solistas, por sí solo no garantiza que las propuestas recibidas sean honestas. Un agente puede declarar una utilidad elevada para conseguir una adjudicación y entregar después una frase de calidad muy inferior a la prometida.

Para estudiar este problema, ColTrain incorpora `DishonestSoloist` (`src/agents/dishonest.py`), un agente adversarial que utiliza una estrategia de tipo *bait-and-switch*: declara sistemáticamente una utilidad elevada (`claimed_utility = 0.97`), pero entrega frases triviales que requieren un esfuerzo mínimo.

Cuando el coordinador utiliza un selector ingenuo que se basa únicamente en la utilidad declarada (`use_verification = False`), el agente deshonesto puede conseguir todas las adjudicaciones y reducir considerablemente la calidad musical del resultado.

Para evitarlo, se ha añadido una capa de verificación y reputación independiente del protocolo de negociación, gestionada por `DirectorBDI` con la ayuda de `CriticAgent`. Así, la comunicación sigue realizándose mediante CNP, pero las propuestas se someten a una evaluación adicional antes de tomar la decisión definitiva. El funcionamiento de este mecanismo se muestra en la siguiente figura:

![Flujo de una ronda CNP con auditoría preventiva, detección de fraude y gestión de reputación](figures/cnp-sequence.png)

La protección se basa en tres mecanismos:

1. **Auditoría preventiva durante la recepción de propuestas:** antes de enviar `ACCEPT_PROPOSAL`, el director evalúa las candidatas recibidas mediante `CriticAgent`. Este comprueba las restricciones estructurales y calcula su utilidad real. A continuación, se compara ese resultado con la utilidad declarada por cada agente. Si la diferencia supera `fraud_gap_threshold = 0.25`, se registra un posible fraude y se aplica la penalización correspondiente. De esta manera, el agente puede ser detectado antes de recibir la adjudicación. En el Experimento 2, este mecanismo permite neutralizar el fraude sin necesidad de iniciar nuevas rondas de negociación (`replan_count = 0.0`).

2. **Verificación posterior a la entrega:** una vez recibido el mensaje `INFORM`, el director vuelve a evaluar la frase entregada. En esta ocasión comprueba tanto el cumplimiento de las restricciones como los umbrales de calidad y honestidad (`min_quality_threshold` y `fraud_gap_threshold`). Esta segunda comprobación permite detectar posibles diferencias entre la propuesta evaluada inicialmente y la frase que finalmente se entrega. Si se detecta un incumplimiento, el director puede iniciar una nueva convocatoria excluyendo al agente responsable.

3. **Actualización de reputación y exclusión de agentes:** cada infracción reduce la reputación del agente en $0{,}40$, mientras que una entrega honesta permite recuperarla en incrementos de $0{,}05$, hasta alcanzar de nuevo el valor máximo de $1{,}00$. La reputación también influye en la puntuación utilizada para seleccionar las propuestas, mediante el factor:

   $$0{,}3 + 0{,}7 \cdot \text{reputación}$$

   En el caso del agente deshonesto, dos infracciones consecutivas reducen su reputación de $1{,}00$ a $0{,}60$ y, posteriormente, a $0{,}20$. Al quedar por debajo del umbral mínimo de participación (`min_reputation_threshold = 0.40`), deja de recibir nuevas convocatorias `CFP` a partir de la siguiente frase. Esto evita que siga participando en las negociaciones y reduce también el tráfico de mensajes innecesarios.

En conjunto, estos mecanismos permiten mantener separado el proceso de negociación de la evaluación de las propuestas. El CNP se ocupa de gestionar la interacción entre agentes, mientras que `CriticAgent` y `DirectorBDI` comprueban que las decisiones tomadas respeten los criterios musicales y de confianza establecidos.

# 5. Optimización multiobjetivo, arco dramático y teoría de juegos
## 5.1. Frente de Pareto y escalarización dinámica

La evaluación de una frase musical no puede reducirse a una única medida de calidad, ya que mejorar un aspecto de la interpretación suele implicar renunciar parcialmente a otro. Priorizar las notas del acorde y su resolución en tiempos fuertes favorece la estabilidad armónica, mientras que introducir *blue notes*, síncopas y silencios aporta expresividad a costa de mayor tensión tonal.

Para representar este compromiso, `CriticAgent` modela la evaluación como un problema de optimización multiobjetivo donde cada frase válida se describe mediante un vector de cuatro métricas:

$$\mathbf{m}(x) = (m_{\text{arm}}, m_{\text{coh}}, m_{\text{var}}, m_{\text{exp}}) \in [0,1]^4$$

correspondientes a armonía, coherencia melódica, variedad y expresividad. Dadas dos propuestas válidas $x$ e $y$, se dice que $x$ **domina en sentido de Pareto** a $y$ ($x \succ y$) cuando obtiene una puntuación igual o superior en todas las métricas y estrictamente superior en al menos una:

$$\forall k \in \{1,\dots,4\},\quad m_k(x) \geq m_k(y) \qquad \text{y} \qquad \exists j \in \{1,\dots,4\},\quad m_j(x) > m_j(y)$$

El **Frente de Pareto** reúne las propuestas no dominadas: soluciones eficientes en las que no es posible mejorar una métrica sin empeorar al menos otra. En ColTrain, `DirectorBDI` aplica `critic.pareto_front()` para descartar las propuestas dominadas antes de elegir la ganadora.

No obstante, pertenecer al Frente de Pareto no implica que una propuesta sea adecuada para cualquier momento del solo. Para incorporar la dimensión temporal, `DirectorBDI` emplea una **escalarización dinámica** guiada por un arco dramático de seis fases (`DEFAULT_DRAMATIC_ARC`), que ajusta los pesos de las cuatro métricas a lo largo de los doce compases:

| Frase (compases) | Acordes | Armonía | Coherencia | Variedad | Expresividad | Perfil favorecido |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 (c. 1–2) | $\text{I}^7$ | $0{,}50$ | $0{,}35$ | $0{,}10$ | $0{,}05$ | Apertura estable (Formal) |
| 2 (c. 3–4) | $\text{I}^7$ | $0{,}45$ | $0{,}35$ | $0{,}10$ | $0{,}10$ | Asentamiento armónico (Formal) |
| 3 (c. 5–6) | $\text{IV}^7$ | $0{,}25$ | $0{,}20$ | $0{,}20$ | $0{,}35$ | Transición y tensión (Expresivo) |
| 4 (c. 7–8) | $\text{I}^7$ | $0{,}15$ | $0{,}15$ | $0{,}20$ | $0{,}50$ | Crecimiento expresivo (Expresivo) |
| 5 (c. 9–10) | $\text{V}^7\text{--}\text{IV}^7$ | $0{,}10$ | $0{,}10$ | $0{,}20$ | $0{,}60$ | Clímax del solo (Expresivo) |
| 6 (c. 11–12) | $\text{I}^7\text{--}\text{V}^7$ | $0{,}50$ | $0{,}35$ | $0{,}10$ | $0{,}05$ | Resolución cadencial (Formal) |

Las primeras frases priorizan estabilidad armónica y coherencia. En la sección central aumenta el peso de la variedad y la expresividad hasta alcanzar el clímax en la quinta frase; y la última recupera los criterios iniciales para un cierre estable. De este modo, la alternancia entre los perfiles Formal y Expresivo **emerge** de la coordinación sin imponer turnos fijos, manteniendo la autonomía de decisión de cada solista.

## 5.2. Formulación en Teoría de Juegos y diseño de mecanismos
Para analizar qué ocurre cuando los intereses individuales de los solistas entran en conflicto con la calidad colectiva, el Experimento 4 plantea un modelo de Teoría de Juegos con dos agentes: $J_1$ (perfil Formal si coopera) y $J_2$ (perfil Expresivo si coopera). Cada uno dispone de dos estrategias puras:

- **Cooperar ($C$):** planificar honestamente mediante `PhraseMDP`, asumiendo un coste de esfuerzo $c_C = 0{,}20$ por frase activa.
- **Defraudar ($D$):** adoptar el comportamiento de `DishonestSoloist`, declarando una utilidad inflada (`claimed_utility = 0.97`) y entregando frases triviales con coste nulo ($c_D = 0{,}00$).

A lo largo de las seis frases del solo, el pago $u$ del jugador $i \in \{1,2\}$ en la frase $t$ viene dado por:

$$u_i^{(t)} = 0{,}65 \cdot \text{win}_i^{(t)} + 1{,}00 \cdot Q^{(t)} \cdot \text{active}_i^{(t)} - c_i^{(t)}$$

donde $\text{win}_i^{(t)} \in \{0,1\}$ indica si obtuvo la adjudicación, $\text{active}_i^{(t)} \in \{0,1\}$ si fue convocado al `CFP`, $Q^{(t)} \in [0,1]$ es la calidad media evaluada por `CriticAgent` y $c_i^{(t)}$ es el coste de esfuerzo. El pago final $U$ de cada jugador es la media de sus pagos por frase:

$$U_i = \frac{1}{6}\sum_{t=1}^{6} u_i^{(t)}$$

Sobre este modelo se comparan dos regímenes institucionales:

- **Negociación sin verificación ni reputación (`NoRep_Unverified`):** el coordinador confía en la utilidad declarada y no penaliza el engaño. Defraudar evita el coste de esfuerzo y permite capturar adjudicaciones, llevando el juego al **Equilibrio de Nash** en $(D,D)$. Este resultado es **Pareto-ineficiente**, ya que la cooperación mutua $(C,C)$ mejora simultáneamente los pagos de ambos agentes y la calidad musical del solo.

- **Interacción repetida con verificación y reputación (`Repeated_WithRep`):** se activan la auditoría preventiva y la exclusión de futuras rondas `CFP` cuando la reputación cae por debajo de `0.40` (Sección 4.4). Aunque defraudar ahorra esfuerzo en las primeras rondas, conduce rápidamente a la exclusión ($\text{active}_i^{(t)} = 0$) y a la pérdida de ingresos futuros.

El propósito del diseño de mecanismos es comprobar si estas reglas desplazan el Equilibrio de Nash desde $(D,D)$ hasta $(C,C)$, logrando un perfil que sea a la vez **óptimo de Pareto** (ningún jugador puede mejorar su pago sin empeorar al otro) y el que maximiza el bienestar colectivo $W = U_1 + U_2$.

# 6. Metodología y resultados experimentales
## 6.1. Protocolo experimental
La evaluación de ColTrain se organiza en cuatro experimentos independientes orientados a validar cada capa del sistema: planificación y aprendizaje individual, robustez ante agentes deshonestos, optimización multiobjetivo con arco dramático e incentivos estratégicos en Teoría de Juegos.

Todos los experimentos utilizan la progresión estándar en Do mayor (`blues_C_standard`, 12 compases / 6 frases) con **$N = 30$ semillas independientes** por configuración, reportando media y desviación típica ($\mu \pm \sigma$) sobre las métricas de `CriticAgent` y los indicadores propios de cada prueba (mensajes ACL, reputación final, alineación al arco o tiempo de ejecución). La batería es reproducible mediante CLI, generando tablas CSV, gráficas PNG y muestras MIDI representativas (`s0` en configuraciones deterministas y la mejor semilla en las estocásticas; esta selección es únicamente para inspección auditiva y no altera el cálculo estadístico sobre las 30 semillas). A continuación, la secuencia de comandos a introducir para la ejecución de los experimentos:
```bash
# Experimento 1 - MDP VS RL
python -m experiments.exp1_planning_vs_rl --seeds 30

# Experimento 2 - CNP
python -m experiments.exp2_cnp_reputation --seeds 30

# Experimento 3 - Frente de Pareto y BDI
python -m experiments.exp3_pareto_bdi --seeds 30

# Experimento 4 - Equilibrio de Nash vVS óptimo de Pareto
python -m experiments.exp4_game_theory --seeds 30
```

Con $N = 30$, las mejores semillas registradas por configuración son `s16` (`Random`), `s12` (`Reactive`), `s0` (*VI Formal y Expresivo*), `s21` (`Q-Learning`), `s22` (CNP) y `s19` (`DirectorBDI` honesto y con deshonesto). Para poder generar los archivos MIDI, *Piano Roll* en PNG y las trazas ACL, en formato JSON, de los mejores resultados sin necesidad de ejecutar los experimentos, será necesario ejecutar este bloque:
```bash
# Experimento 1
python -m src.main --mode random --progression blues_C_standard --seed 16
python -m src.main --mode reactive --progression blues_C_standard --seed 12
python -m src.main --mode formal_vi --gamma 0.10 --progression blues_C_standard --seed 0
python -m src.main --mode formal_vi --gamma 0.95 --progression blues_C_standard --seed 0
python -m src.main --mode qlearning --gamma 0.95 --progression blues_C_standard --seed 21

# Experimento 3
python -m src.main --mode expressive_vi --gamma 0.95 --progression blues_C_standard --seed 0
python -m src.main --mode cnp --gamma 0.95 --progression blues_C_standard --seed 22

# Experimentos 2, 3 y 4
python -m src.main --mode bdi --gamma 0.95 --progression blues_C_standard --seed 19
python -m src.main --mode bdi --with-dishonest --gamma 0.95 --progression blues_C_standard --seed 19
```

## 6.2. Experimento 1: planificación MDP frente a aprendizaje por refuerzo (*Q-Learning*)
El primer experimento estudia hasta qué punto la planificación secuencial mejora la calidad de las frases generadas frente a las estrategias aleatorias y reactivas. Para ello, se comparan cinco configuraciones sobre `FormalProfile`: dos líneas base (`Random` y `Reactive`), dos planificadores exactos por *Value Iteration* ($\gamma = 0{,}10$ y $\gamma = 0{,}95$) y un agente libre de modelo (`Q-Learning`, entrenado 1500 episodios por frase con $\gamma = 0{,}95$).

| Configuración | Armonía | Coherencia | Variedad | Expresividad | Media global | Tiempo (ms) |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `Random` | $0{,}422 \pm 0{,}071$ | $0{,}393 \pm 0{,}065$ | $0{,}753 \pm 0{,}032$ | $0{,}486 \pm 0{,}074$ | $0{,}513 \pm 0{,}030$ | $0{,}05 \pm 0{,}01$ |
| `Reactive` | $0{,}852 \pm 0{,}017$ | $0{,}934 \pm 0{,}026$ | $0{,}484 \pm 0{,}031$ | $0{,}228 \pm 0{,}036$ | $0{,}624 \pm 0{,}016$ | $0{,}11 \pm 0{,}02$ |
| `VI (g=0.10)` | $0{,}985 \pm 0{,}000$ | $0{,}928 \pm 0{,}000$ | $0{,}523 \pm 0{,}000$ | $0{,}476 \pm 0{,}000$ | **$0{,}728 \pm 0{,}000$** | $240{,}6 \pm 5{,}7$ |
| `VI (g=0.95)` | $0{,}976 \pm 0{,}000$ | **$0{,}938 \pm 0{,}000$** | $0{,}530 \pm 0{,}000$ | $0{,}457 \pm 0{,}000$ | $0{,}725 \pm 0{,}000$ | $623{,}2 \pm 18{,}6$ |
| `Q-Learning` | $0{,}873 \pm 0{,}024$ | $0{,}801 \pm 0{,}025$ | $0{,}543 \pm 0{,}026$ | $0{,}480 \pm 0{,}025$ | $0{,}675 \pm 0{,}009$ | $228{,}6 \pm 1{,}8$ |

Comparativa de métricas musicales entre configuraciones del Experimento 1:

![Comparativa de métricas musicales entre configuraciones del Experimento 1](figures/exp1_comparison.png)

Curva de convergencia de *Q-Learning* frente al óptimo de *Value Iteration*:

![Curva de convergencia de Q-Learning frente al óptimo de Value Iteration](figures/exp1_ql_convergence.png)

Todas las configuraciones logran una validez estructural del $100\,\%$ gracias a `ReactiveLayer`. Sin embargo, las diferencias entre sus resultados muestran que cumplir las condiciones estructurales no es suficiente para generar frases musicalmente satisfactorias.

De ambas métricas se pueden realizar tres observaciones:

- **La variedad aislada no garantiza musicalidad.** `Random` obtiene la mayor variedad ($0{,}753$) por su aleatoriedad, pero presenta resultados considerablemente inferiores en armonía ($0{,}422$) y coherencia ($0{,}393$), confirmando la necesidad de evaluar múltiples dimensiones simultáneamente.

- **Ventaja de la planificación y efecto de $\gamma$.** `VI (g=0.95)` alcanza $0{,}725$ de media global ($+41{,}2\,\%$ sobre `Random` y $+16{,}1\,\%$ sobre `Reactive`). Al ser la función de recompensa densa (valora cada paso), `VI (g=0.10)` obtiene una media muy cercana ($0{,}728$). No obstante, $\gamma = 0{,}95$ mejora la coherencia ($0{,}938$ frente a $0{,}928$) y la variedad ($0{,}530$ frente a $0{,}523$) a costa de $2{,}59\times$ más tiempo de cómputo.

- **Compromiso entre *Value Iteration* (VI) y *Q-Learning* en las condiciones evaluadas.** Con 1500 episodios por frase, `Q-Learning` supera a `Reactive` en un $+8{,}0\,\%$ y alcanza el $93{,}0\,\%$ de la calidad global de `VI (g=0.95)` en un $63{,}3\,\%$ menos de tiempo ($228{,}6$ ms frente a $623{,}2$ ms). Este ahorro temporal **no debe interpretarse como una superioridad general de *Q-Learning***, sino como consecuencia del presupuesto fijo de episodios frente al número de iteraciones que requiere VI con $\gamma = 0{,}95$ (aumentar los episodios para igualar la calidad de VI elevaría su tiempo por encima de este). En términos prácticos, **planificar con VI es preferible** cuando el modelo $(P, R)$ es conocido y el espacio de estados es acotado (garantiza optimalidad exacta con $\sigma = 0$), mientras que ***Q-Learning* resulta ventajoso** cuando la dinámica o la recompensa son desconocidas —por ejemplo, retroalimentación de un músico humano— o cuando el espacio de estados crece combinatoriamente y dificulta barrer todo $S \times A$.

En conjunto, el experimento confirma que la planificación mediante MDP proporciona los mejores resultados globales dentro de las configuraciones evaluadas. Por su parte, *Q-Learning* demuestra que es posible aproximarse a ese rendimiento sin disponer de un modelo explícito de transición y recompensa, aunque con una ligera pérdida de calidad y una mayor variabilidad entre ejecuciones.

## 6.3. Experimento 2: CNP, verificación y reputación frente a agentes deshonestos
El segundo experimento analiza la robustez del protocolo de coordinación cuando uno de los participantes intenta obtener ventaja mediante declaraciones engañosas.

Se compara una ejecución de referencia con dos solistas honestos (`Honest_BDI`) frente a la incorporación de `DishonestSoloist` sin protección (`Dishonest_NoVerif`) y con auditoría preventiva y reputación (`Dishonest_WithVerif`).

| Escenario | Armonía | Coherencia | Expresividad | Media global | Victoria deshonesta (%) | Reputación final | Fraudes | Mensajes ACL | Tiempo (ms) |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `Honest_BDI` | $0{,}782 \pm 0{,}016$ | $0{,}958 \pm 0{,}015$ | $0{,}748 \pm 0{,}004$ | **$0{,}753 \pm 0{,}003$** | $0{,}0\,\%$ | — | $0{,}0$ | $42$ | $1336{,}8 \pm 14{,}8$ |
| `Dishonest_NoVerif` | $0{,}201 \pm 0{,}058$ | $0{,}398 \pm 0{,}014$ | $0{,}162 \pm 0{,}063$ | $0{,}190 \pm 0{,}027$ | $100{,}0\,\%$ | $1{,}00$ | $0{,}0$ | $60$ | $1371{,}4 \pm 11{,}2$ |
| `Dishonest_WithVerif` | $0{,}782 \pm 0{,}016$ | $0{,}958 \pm 0{,}015$ | $0{,}748 \pm 0{,}004$ | **$0{,}753 \pm 0{,}003$** | **$0{,}0\,\%$** | $0{,}20$ | $2{,}0$ | $48$ | $1357{,}2 \pm 14{,}7$ |

En la siguiente figura se puede apreciar el impacto del agente deshonesto y de la capa de verificación/reputación en la calidad y en los mensajes ACL:

![Impacto del agente deshonesto y de la capa de verificación/reputación en la calidad y en los mensajes ACL](figures/exp2_reputation_impact.png)

En `Dishonest_NoVerif`, tal y como se puede apreciar en la gráfica superior, el agente deshonesto gana el $100\,\%$ de las frases con su puja inflada (`0.97`) y reduce la calidad global un **$-74{,}8\,\%$** ($0{,}753 \to 0{,}190$), hundiendo la variedad a $0{,}000$. 

Al activar la verificación y reputación, `DirectorBDI` detecta la discrepancia antes de emitir `ACCEPT_PROPOSAL` (`replan_count = 0.0`), recupera el **$100\,\%$ de la calidad de referencia** ($0{,}753$) y excluye al infractor tras dos incidentes (reputación $1{,}00 \to 0{,}60 \to 0{,}20 < 0{,}40$). Esta exclusión recorta además el tráfico en un **$-20{,}0\,\%$** respecto al escenario vulnerable ($48$ frente a $60$ mensajes ACL), con una sobrecarga temporal de solo $+20{,}4$ ms ($+1{,}5\,\%$) frente a `Honest_BDI`.

Los resultados del experimento ponen de manifiesto que la verificación no solo permite detectar comportamientos deshonestos, sino que también evita que estos sigan consumiendo recursos de comunicación una vez identificados. En la configuración evaluada, la combinación de auditoría preventiva y reputación permite recuperar completamente la calidad musical de referencia.

## 6.4. Experimento 3: Frente de Pareto y arco dramático
El tercer experimento estudia cómo influye el criterio de selección del coordinador en la distribución de las frases entre solistas con preferencias musicales diferentes.

En esta prueba se comparan los solistas individuales (`Formal_Only`, `Expressive_Only`), una negociación CNP con suma ponderada fija (`Fixed_Weighted_CNP`, pesos de $0{,}25$) y la arquitectura completa (`DirectorBDI_Pareto`).

Además de las métricas musicales, se consideran dos indicadores específicos: `arc_score`, que mide la correspondencia entre las características musicales de cada frase y los pesos establecidos por el arco dramático, y la tasa de alternancia entre los solistas.

| Configuración | Armonía | Coherencia | Expresividad | Media unif. | `arc_score` | Vict. (F / E) | Alternancia | Tiempo (ms) |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `Formal_Only` | $0{,}976 \pm 0{,}000$ | $0{,}938 \pm 0{,}000$ | $0{,}457 \pm 0{,}000$ | $0{,}725 \pm 0{,}000$ | $0{,}739 \pm 0{,}000$ | $6{,}00 / 0{,}00$ | $0{,}00$ | $644{,}8 \pm 51{,}2$ |
| `Expressive_Only` | $0{,}670 \pm 0{,}000$ | $0{,}934 \pm 0{,}000$ | $0{,}957 \pm 0{,}000$ | $0{,}762 \pm 0{,}000$ | $0{,}806 \pm 0{,}000$ | $0{,}00 / 6{,}00$ | $0{,}00$ | $727{,}5 \pm 25{,}5$ |
| `Fixed_Weighted_CNP` | $0{,}686 \pm 0{,}029$ | $0{,}926 \pm 0{,}015$ | $0{,}948 \pm 0{,}027$ | $0{,}765 \pm 0{,}005$ | $0{,}808 \pm 0{,}008$ | $0{,}13 / 5{,}87$ | $0{,}05$ | $1374{,}7 \pm 23{,}1$ |
| `DirectorBDI_Pareto` | $0{,}782 \pm 0{,}016$ | **$0{,}958 \pm 0{,}015$** | $0{,}748 \pm 0{,}004$ | $0{,}753 \pm 0{,}003$ | **$0{,}858 \pm 0{,}002$** | **$3{,}00 / 3{,}00$** | **$0{,}40$** | $1397{,}4 \pm 53{,}0$ |

Para evaluar los resultados de este experimento, se comentarán dos gráficas:

1. Mapa 2D Armonía-Expresividad con ofertas candidatas, Frente de Pareto y las selecciones realizadas por `DirectorBDI`:

![Mapa 2D Armonía–Expresividad con ofertas candidatas, Frente de Pareto y selecciones de DirectorBDI](figures/exp3_pareto_2d.png)

2. Evolución frase a frase de Armonía y Expresividad en `DirectorBDI_Pareto` frente a `Fixed_Weighted_CNP`:

![Evolución frase a frase de Armonía y Expresividad en DirectorBDI_Pareto frente a Fixed_Weighted_CNP](figures/exp3_dramatic_arc.png)

Los perfiles individuales confirman el compromiso multiobjetivo: `Formal_Only` domina en armonía ($0{,}976$ frente a $0{,}670$) y `Expressive_Only` en expresividad ($0{,}957$ frente a $0{,}457$). Con pesos fijos (`Fixed_Weighted_CNP`), la mayor media uniforme del perfil Expresivo deriva en un monopolio casi total: se adjudica **$5{,}87$ de las $6$ frases ($97{,}8\,\%$)**. Este resultado muestra una limitación importante de la escalarización estática: aunque permite comparar propuestas mediante una puntuación única, no garantiza un reparto equilibrado ni una evolución musical adaptada a la estructura de la pieza.

La configuración `DirectorBDI_Pareto` presenta un comportamiento diferente: filtra primero las candidatas dominadas y aplica los pesos correspondientes a cada fase del arco dramático, logrando un reparto equilibrado **$3{,}00 / 3{,}00$** (apertura y cierre Formales; desarrollo y clímax Expresivos). Esta distribución eleva el `arc_score` a $0{,}858$ ($+16{,}0\,\%$ sobre `Formal_Only` y $+6{,}2\,\%$ sobre `Fixed_Weighted_CNP`) y alcanza la mayor coherencia melódica global ($0{,}958$), con una sobrecarga temporal de apenas $+1{,}7\,\%$ ($+22{,}7$ ms) frente a `Fixed_Weighted_CNP`.

En conjunto, los resultados respaldan el uso combinado del Frente de Pareto y del arco dramático cuando el objetivo no es únicamente maximizar una puntuación global, sino construir una interpretación en la que las preferencias de distintos agentes contribuyan a una evolución musical equilibrada.

## 6.5. Experimento 4: Equilibrio de Nash frente a óptimo de Pareto
El último experimento analiza cómo influyen los mecanismos institucionales de verificación y reputación en los incentivos de los agentes. Para ello, se evalúan las cuatro combinaciones de estrategias posibles entre dos jugadores: cooperación mutua $\{C, C\}$, cooperación unilateral de cada jugador $\{C, D\}$ y $\{D, C\}$, y deserción mutua $\{D, D\}$.

Estas combinaciones se estudian bajo dos regímenes: `NoRep_Unverified`, sin auditoría ni reputación, y `Repeated_WithRep`, que incorpora verificación preventiva y exclusión progresiva de los agentes que incumplen sus compromisos.

La siguiente tabla recoge los pasos medios de cada jugador ($U_1$) y ($U_2$), el bienestar social ($W = U_1 + U_2$) y la calidad musical global ($Q$):

| Régimen | Perfil | Pago $J_1$ ($U_1$) | Pago $J_2$ ($U_2$) | Bienestar ($W$) | Calidad ($Q$) |
| :-: | :-: | :-: | :-: | :-: | :-: |
| `NoRep_Unverified` | $(C, C)$ | $+0{,}562 \pm 0{,}000$ | $+1{,}212 \pm 0{,}000$ | $+1{,}774 \pm 0{,}000$ | $0{,}762 \pm 0{,}000$ |
| `NoRep_Unverified` | $(C, D)$ | $-0{,}019 \pm 0{,}021$ | $+0{,}831 \pm 0{,}021$ | $+0{,}812 \pm 0{,}041$ | $0{,}181 \pm 0{,}021$ |
| `NoRep_Unverified` | $(D, C)$ | $+0{,}842 \pm 0{,}025$ | $-0{,}008 \pm 0{,}025$ | $+0{,}833 \pm 0{,}050$ | $0{,}192 \pm 0{,}025$ |
| `NoRep_Unverified` | **$(D, D)$ *(Nash)*** | $+0{,}509 \pm 0{,}334$ | $+0{,}509 \pm 0{,}318$ | $+1{,}019 \pm 0{,}045$ | $0{,}184 \pm 0{,}022$ |
| `Repeated_WithRep` | **$(C, C)$ *(Nash + Pareto)*** | **$+0{,}878 \pm 0{,}003$** | **$+0{,}878 \pm 0{,}003$** | **$+1{,}756 \pm 0{,}006$** | **$0{,}753 \pm 0{,}003$** |
| `Repeated_WithRep` | $(C, D)$ | $+1{,}177 \pm 0{,}005$ | $+0{,}250 \pm 0{,}001$ | $+1{,}427 \pm 0{,}005$ | $0{,}727 \pm 0{,}005$ |
| `Repeated_WithRep` | $(D, C)$ | $+0{,}255 \pm 0{,}003$ | $+1{,}214 \pm 0{,}005$ | $+1{,}469 \pm 0{,}007$ | $0{,}764 \pm 0{,}005$ |
| `Repeated_WithRep` | $(D, D)$ | $+0{,}509 \pm 0{,}334$ | $+0{,}509 \pm 0{,}318$ | $+1{,}019 \pm 0{,}045$ | $0{,}184 \pm 0{,}022$ |

Desplazamiento de los pagos estratégicos y de la calidad musical entre regímenes:

![Desplazamiento de los pagos estratégicos y de la calidad musical entre regímenes (Experimento 4)](figures/exp4_nash_vs_pareto.png)

Los resultados muestran que la introducción de mecanismos de verificación y reputación modifica sustancialmente los incentivos de los participantes, confirmando cómo el diseño institucional transforma el equilibrio del juego:

- **Régimen sin verificación ni reputación (`NoRep_Unverified`).** En este caso, la deserción resulta más ventajosa para ambos jugadores con independencia de la estrategia elegida por el contrario. Para $J_1$, $D$ es una estrategia estrictamente dominante tanto frente a $C$ ($0{,}842 > 0{,}562$) como frente a $D$ ($0{,}509 > -0{,}019$). En el caso de $J_2$, dado que sin arco dramático ganaría todas las frases en $(C, C)$, frente a $C$ preferiría cooperar ($1{,}212 > 0{,}831$); sin embargo, anticipando que $J_1$ jugará racionalmente $D$, la mejor respuesta de $J_2$ es también $D$ ($0{,}509 > -0{,}008$). Por **eliminación iterada de estrategias estrictamente dominadas**, el único Equilibrio de Nash es $(D, D)$, un resultado **Pareto-ineficiente** frente a $(C, C)$ (que mejora estrictamente a ambos jugadores, eleva el bienestar en $+74{,}1\,\%$ y la calidad musical en $+313{,}1\,\%$).

- **Régimen repetido con verificación y reputación (`Repeated_WithRep`).** La auditoría y exclusión invierten los incentivos y convierten a $C$ en estrategia estrictamente dominante para ambos jugadores ($0{,}878 > 0{,}255$ y $1{,}177 > 0{,}509$ para $J_1$; $0{,}878 > 0{,}250$ y $1{,}214 > 0{,}509$ para $J_2$). El único Equilibrio de Nash se desplaza a $(C, C)$. Comprobando las cuatro combinaciones de la matriz, $(C, C)$ es **óptimo de Pareto en la configuración ejecutada** —ningún otro perfil mejora a un jugador sin empeorar al otro: $(C, D)$ perjudica a $J_2$, $(D, C)$ perjudica a $J_1$ y $(D, D)$ empeora a ambos— y maximiza el bienestar social ($+72{,}4\,\%$ en $W$ y $+308{,}2\,\%$ en calidad frente a $(D, D)$).

- **Equidad y resistencia a desviaciones unilaterales.** En `Repeated_WithRep`, el arco dramático equilibra los pagos en $(C, C)$ ($U_1 = U_2 = +0{,}878$), frente a la fuerte asimetría sin arco ($0{,}562$ frente a $1{,}212$). Además, ante deserciones unilaterales ($(C, D)$ o $(D, C)$), la exclusión del infractor mantiene la calidad global por encima de $0{,}727$. Por último, la elevada desviación individual en $(D, D)$ ($\sigma \approx 0{,}33$) frente a la estabilidad de $W$ ($\sigma = 0{,}045$) se debe a la alternancia del orden de inscripción entre semillas pares e impares para desempatar simétricamente cuando ambos declaran `0.97`.

En definitiva, el experimento muestra que la estructura de incentivos condiciona directamente el comportamiento de los agentes. Sin verificación ni reputación, la deserción constituye la estrategia dominante y conduce a un equilibrio de baja calidad. Al incorporar auditoría, reputación y exclusión progresiva, la cooperación pasa a ser la alternativa más beneficiosa para ambos participantes, alineando el equilibrio individual con un resultado de mayor calidad musical y bienestar colectivo.

# 7. Conclusiones, limitaciones y opinión personal
## 7.1. Síntesis de hallazgos
El desarrollo y la evaluación experimental de **ColTrain** han permitido comprobar que la composición colaborativa de solos de blues constituye un entorno adecuado para explorar e integrar algunos de los principales paradigmas de los sistemas multiagente actuales. A través de los cuatro experimentos realizados ($N = 30$ semillas por configuración), se han obtenido resultados que permiten extraer cuatro conclusiones principales:

- **Planificación secuencial frente a aprendizaje y reglas locales (Experimento 1).** Los resultados muestran que modelar la generación de cada frase como un MDP de horizonte finito y resolverlo mediante *Value Iteration* ($\gamma = 0{,}95$) ofrece mejores resultados que las estrategias aleatorias ($+41{,}2\,\%$) y reactivas ($+16{,}1\,\%$). Además, la incorporación de una capa reactiva de seguridad permite mantener una validez estructural del $100\,\%$. Por otro lado, *Q-Learning* consigue aproximarse al rendimiento de la planificación óptima, alcanzando un $93{,}0\,\%$ del resultado obtenido por `VI (g=0.95)`, sin necesidad de conocer previamente la dinámica del entorno ni su función de recompensa. Estos resultados ponen de manifiesto que ambos enfoques tienen ámbitos de aplicación diferentes: *Value Iteration* resulta especialmente adecuado cuando se dispone de un modelo conocido y un espacio de estados discreto, mientras que el aprendizaje por refuerzo ofrece mayores posibilidades cuando las recompensas son desconocidas o el problema tiene una complejidad que dificulta la resolución exacta.

- **Separación entre negociación y confianza (Experimento 2).** El protocolo *Contract Net* proporciona un mecanismo eficaz para gestionar la comunicación y la asignación de tareas entre agentes. Sin embargo, los experimentos también muestran que la negociación, por sí sola, no es suficiente para garantizar un comportamiento honesto. La presencia de un único agente oportunista provoca que este acapare el $100\,\%$ de las frases, reduciendo la calidad del solo en un $74{,}8\,\%$. La incorporación de un mecanismo independiente de auditoría preventiva (`CriticAgent`), junto con un sistema de reputación gestionado por `DirectorBDI`, permite detectar y evitar estas situaciones antes de adjudicar las tareas. De esta manera, se recupera el $100\,\%$ de la calidad de referencia y, tras dos infracciones, se excluye al agente deshonesto, reduciendo además el tráfico ACL en un $20{,}0\,\%$ respecto al escenario sin verificación. Todo ello supone un incremento del tiempo de ejecución de apenas un $1{,}5\,\%$ frente al escenario honesto de referencia. Por tanto, los resultados respaldan la conveniencia de separar los mecanismos de negociación de aquellos encargados de supervisar la fiabilidad de los participantes.

- **Generación de estructura musical mediante Pareto y arco dramático (Experimento 3).** La utilización de una escalarización estática con pesos fijos favorece de forma excesiva al perfil Expresivo, que recibe el $97{,}8\,\%$ de las adjudicaciones, limitando considerablemente la participación del perfil Formal. En cambio, combinar el Frente de Pareto —que permite descartar las propuestas dominadas— con una ponderación dinámica basada en un arco dramático produce un reparto equilibrado entre los agentes ($3{,}00 / 3{,}00$). Esta configuración obtiene también la mejor alineación con la estructura narrativa prevista (`arc_score = 0.858`) y la mayor coherencia melódica global ($0{,}958$). Uno de los aspectos más relevantes de este resultado es que ninguno de los solistas conoce de antemano la planificación completa de los doce compases ni dispone de turnos asignados de forma rígida: la estructura y el contraste entre estilos surgen progresivamente a partir de las interacciones entre los agentes y de los mecanismos de selección y coordinación empleados.

- **Diseño de mecanismos e incentivos para la cooperación (Experimento 4).** En ausencia de mecanismos de verificación y memoria, los agentes terminan optando por la deserción, lo que conduce al sistema hacia un Equilibrio de Nash Pareto-ineficiente, $(D, D)$, con una calidad reducida ($Q = 0{,}184$). Sin embargo, al introducir interacción repetida, verificación de las acciones y mecanismos de exclusión basados en la reputación, el comportamiento cooperativo pasa a ser la estrategia estrictamente dominante para ambos agentes. Como consecuencia, el equilibrio se desplaza hacia $(C, C)$, alcanzando un resultado eficiente en sentido de Pareto, equilibrado ($U_1 = U_2 = +0{,}878$) y resistente frente a desviaciones unilaterales. Este experimento pone de manifiesto la importancia que tienen los incentivos y los mecanismos de supervisión a la hora de favorecer la cooperación en entornos multiagente.

En conjunto, los cuatro experimentos muestran que la calidad de un sistema multiagente no depende únicamente de la capacidad individual de sus agentes, sino también de cómo se coordinan, negocian, supervisan y adaptan sus decisiones. En ColTrain, esta combinación permite abordar la generación musical como un problema de planificación y, al mismo tiempo, como un proceso de colaboración entre entidades con objetivos y preferencias diferentes.

## 7.2. Limitaciones actuales
A pesar de los resultados obtenidos, es importante tener en cuenta algunas limitaciones del sistema y del propio diseño experimental. Estas restricciones no invalidan las conclusiones alcanzadas, pero sí delimitan el alcance de los resultados y permiten identificar aspectos que podrían mejorarse en futuras versiones:

- **Discretización y horizonte de planificación local.** La utilización de una rejilla fija de corcheas y de un rango de dos octavas (`[60, 84]`) simplifica el espacio de estados y hace viable la resolución exacta del MDP. No obstante, esta decisión también limita la expresividad musical del sistema. En particular, dificulta la representación de recursos característicos del blues, como los tresillos complejos, las variaciones de *microtiming* o las frases que se desarrollan de forma natural entre distintas secciones. Además, la continuidad entre frases consecutivas se modela únicamente a partir de la última nota ejecutada (`prev_pitch`), sin incorporar una memoria que permita mantener o desarrollar ideas musicales a lo largo de intervenciones más extensas.

- **Evaluación basada exclusivamente en métricas simbólicas.** Las valoraciones realizadas por `CriticAgent` se apoyan en heurísticas derivadas de la teoría musical. Este enfoque permite obtener resultados reproducibles y facilita la comparación objetiva entre configuraciones, además de dificultar que los agentes consigan puntuaciones elevadas mediante comportamientos triviales. Sin embargo, una evaluación basada en reglas y métricas simbólicas no puede reflejar por completo la percepción musical humana. Por ello, sería necesario complementar los resultados con pruebas de escucha y valoraciones realizadas por músicos y oyentes.

- **Limitaciones derivadas del diseño experimental.** Algunas características del banco de pruebas influyen en los resultados observados. Por ejemplo, el uso de recompensas densas, calculadas paso a paso, reduce las diferencias de rendimiento entre valores bajos ($\gamma = 0{,}10$) y altos ($\gamma = 0{,}95$) del factor de descuento. Asimismo, la auditoría preventiva permite detectar las propuestas fraudulentas antes de enviar `ACCEPT_PROPOSAL`, por lo que `replan_count = 0.0` en los experimentos realizados. Esto significa que no se ha llegado a evaluar el escenario más exigente, en el que un agente presenta inicialmente una propuesta legítima, obtiene la adjudicación y posteriormente entrega un resultado diferente al comprometido.

- **Ejecución *offline** y escala reducida.** Aunque el sistema genera el acompañamiento armónico y rítmico mediante algoritmos, estos componentes no participan en el proceso de deliberación multiagente. Además, la generación de componentes musicales se realiza fuera de línea, por lo que todavía no se ha evaluado el comportamiento del sistema en un contexto de improvisación en tiempo real. Estas decisiones permiten mantener un entorno experimental controlado, pero limitan su aplicación directa a situaciones de interpretación musical interactiva.


## 7.3. Valoración personal y reflexión sobre la IA en la creación artística
Más allá de los resultados numéricos, el desarrollo de ColTrain ha resultado especialmente didáctico desde dos perspectivas relacionadas con el propio proceso de diseño e ingeniería.

La primera tiene que ver con el diseño y ajuste de los perfiles de recompensa (`FormalProfile` y `ExpressiveProfile`). Traducir conceptos e intuiciones musicales a funciones matemáticas concretas ha sido uno de los retos más importantes del proyecto. Decidir cómo debe resolver una quinta disminuida, cuándo resulta conveniente introducir un silencio para dar espacio a una frase o cómo evitar que el planificador genere patrones demasiado repetitivos ha requerido un proceso iterativo dedicado a escuchar los resultados, analizarlos y ajustar los criterios de evaluación, comprobando que una puntuación elevada desde el punto de vista matemático no siempre se corresponde con una frase musical convincente.

El segundo aspecto especialmente satisfactorio ha sido comprobar cómo emerge el comportamiento colaborativo a partir de las interacciones entre los agentes. Sin establecer turnos rígidos ni programar de antemano una distribución de las intervenciones, dos solistas con prioridades diferentes consiguen repartirse el desarrollo del solo y construir una estructura musical coherente. Observar cómo este comportamiento aparece como consecuencia de los incentivos, la negociación y la selección mediante el Frente de Pareto ha sido una de las experiencias más enriquecedoras del desarrollo.

Por otra parte, el proyecto también ha servido para reflexionar sobre el papel que puede desempeñar la inteligencia artificial en la creación artística. Los sistemas de este tipo ofrecen posibilidades muy atractivas como herramientas de exploración, experimentación o apoyo al aprendizaje de la teoría musical y de los procesos de coordinación. Sin embargo, su capacidad para generar resultados variados y estructuralmente coherentes no debe confundirse con la creatividad o la intención artística humanas.

Incluso cuando se introduce cierto grado de aleatoriedad, como ocurre con la exploración $\varepsilon$-greedy o el aprendizaje mediante prueba y error, las variaciones obtenidas no equivalen necesariamente a una decisión artística consciente. La espontaneidad, las sinergias entre músicos y público, o la capacidad de romper una regla de forma deliberada para conseguir un determinado efecto expresivo siguen siendo aspectos difíciles de representar mediante mecanismos computacionales.

Por ello, considero que el principal valor de proyectos como ColTrain no está en intentar sustituir al músico, sino en explorar nuevas formas de colaboración entre la inteligencia artificial y las personas, así como en comprender mejor cómo pueden interactuar la planificación, los incentivos y la coordinación en un entorno creativo. Desde esta perspectiva, la inteligencia artificial puede convertirse en una herramienta para ampliar las posibilidades de experimentación musical, sin que ello implique restar importancia al papel de la sensibilidad y la creatividad humanas.

# 8. Fuentes y referencias
La base teórica y metodológica de **ColTrain** procede fundamentalmente de los apuntes de la asignatura **Síntesis, Verificación y Razonamiento de Agentes Inteligentes (SVRAI)**, impartida en el Máster Universitario en Lógica, Computación e Inteligencia Artificial de la Universidad de Sevilla, así como de los enlaces y especificaciones técnicas referenciados dentro de cada tema.

En particular, los distintos componentes del sistema se apoyan en los siguientes contenidos del temario:

- **Tema 1 (Agentes y entornos):** especificación PEAS de los agentes (solistas y director), clasificación de las propiedades del entorno musical (observabilidad parcial/total, determinismo frente a incertidumbre social, secuencialidad y carácter discreto/multiagente) y diseño de la medida de rendimiento en `CriticAgent`.

- **Tema 2 (Arquitecturas de agentes):** arquitectura híbrida en tres capas (`ReactiveLayer`, `DeliberativeLayer` y `SocialLayer`) con prioridad de seguridad para los solistas, y modelo deliberativo BDI (`DirectorBDI`) con distinción entre deseos en conflicto, persistencia de intenciones y criterios de reconsideración.

- **Tema 3 (Planificación y aprendizaje por refuerzo):** formulación de la generación melódica como Proceso de Decisión de Markov (MDP), resolución exacta mediante *Value Iteration*, análisis del factor de descuento $\gamma$ y contraste con el aprendizaje libre de modelo mediante *Q-Learning* tabular con exploración $\varepsilon$-greedy.

- **Tema 4 (Comunicación, protocolos e interacción):** lenguaje de comunicación entre agentes basado en **FIPA-ACL** (performativos y ontología compartida), delegación de tareas mediante el **Contract Net Protocol (CNP)** frente a subastas y separación entre el protocolo de negociación y la capa independiente de verificación y reputación ante agentes deshonestos.

- **Tema 5 (Sistemas multiagente, optimización y teoría de juegos):** distinción entre propiedades individuales y comportamiento emergente (arco dramático), optimización multiobjetivo mediante dominancia y **Frente de Pareto**, análisis en teoría de juegos (eliminación iterada de estrategias dominadas, Equilibrio de Nash frente a óptimo de Pareto) e influencia de la interacción repetida y el diseño de mecanismos sobre la cooperación.

### Documentación técnica y estándares consultados
- **Apuntes de SVRAI (Temas 1 a 5)** y enlaces complementarios incluidos en el material docente de la asignatura. Máster Universitario en Lógica, Computación e Inteligencia Artificial, Universidad de Sevilla (curso 2025/2026).

- **FIPA (Foundation for Intelligent Physical Agents).** *FIPA ACL Message Structure Specification* (SC00061G) y *FIPA Contract Net Interaction Protocol Specification* (SC00029H), consultados a través de los enlaces del Tema 4.

- **Mido — MIDI Objects for Python.** Documentación oficial para la generación, secuenciación y exportación de pistas MIDI (`https://mido.readthedocs.io/`).

- **NumPy y Matplotlib.** Documentación oficial empleada para el cálculo numérico, agregación estadística y generación de gráficas experimentales y *Piano Rolls*.

---

# Anexo A. Catálogo de muestras MIDI y guía de escucha
El conjunto completo de artefactos generados durante la evaluación experimental de **ColTrain** ($N = 30$ semillas por configuración) —que incluye tablas CSV, gráficas PNG, trazas JSON, representaciones *Piano Roll* y muestras MIDI— está disponible en la *Release* `v1.0.0` del repositorio del proyecto, dentro del archivo `coltrain_results_v1.0.zip`. Adicionalmente, para facilitar una escucha rápida y directa sin necesidad de disponer de un sintetizador o reproductor MIDI, en la carpeta adjunta de dicha *Release* se incluyen los correspondientes archivos de audio en formato `.mp3`, generados a partir de las muestras MIDI utilizando instrumentos virtuales de **GarageBand**.

Para cada configuración experimental se ha exportado el archivo MIDI correspondiente a la mejor semilla, seleccionada de acuerdo con el criterio principal de evaluación de cada experimento: `composite` en los Experimentos 1 y 2, `arc_score` en el Experimento 3 y `solo_quality` en el Experimento 4. En aquellas configuraciones deterministas, donde todas las semillas producen resultados idénticos, se ha seleccionado la semilla `s0`.

La siguiente tabla recoge las muestras MIDI disponibles (junto con sus equivalentes en `.mp3`) e indica los principales aspectos musicales o comportamientos del sistema que se pueden apreciar al escucharlas.

| Experimento | Archivo MIDI (`output/exp*_midis/`) | Configuración | Rasgo musical o fenómeno a observar |
| :-: | :-: | :-: | :-: |
| 1 | `exp1_random_best_s16.mid` | `Random` | Saltos melódicos poco relacionados entre sí y disonancias frecuentes, a pesar de la elevada entropía de las decisiones |
| 1 | `exp1_reactive_best_s12.mid` | `Reactive` | Notas generalmente consonantes, pero con un fraseo plano, repetitivo y escasamente articulado |
| 1 | `exp1_vi_g010_best_s0.mid` | `VI (g=0.10)` | Buena resolución armónica local, especialmente en los tiempos fuertes, siguiendo el perfil Formal |
| 1 | `exp1_vi_g095_best_s0.mid` | `VI (g=0.95)` | Contornos melódicos más coherentes y finales de frase con resoluciones mejor definidas |
| 1 | `exp1_qlearning_best_s21.mid` | `Q-Learning` | Comportamiento musical próximo al de `VI`, aprendido sin disponer de un modelo explícito, aunque con algunas irregularidades |
| 2 | `exp2_honest_bdi_best_s19.mid` | `Honest_BDI` | Alternancia equilibrada entre los perfiles Formal y Expresivo |
| 2 | `exp2_dishonest_noverif_best_s2.mid` | `Dishonest_NoVerif` | Deterioro general de la composición: el agente intruso impone un motivo repetitivo y de baja calidad |
| 2 | `exp2_dishonest_withverif_best_s19.mid` | `Dishonest_WithVerif` | Recuperación de la calidad musical de referencia tras detectar y neutralizar al agente deshonesto |
| 3 | `exp3_formal_only_best_s0.mid` | `Formal_Only` | Consonancia estable a lo largo de las seis frases, con un nivel de tensión musical relativamente bajo |
| 3 | `exp3_expressive_only_best_s0.mid` | `Expressive_Only` | Uso destacado de *blue notes*, síncopas y *bends*, sin una fase clara de reposo o resolución |
| 3 | `exp3_fixed_weighted_cnp_best_s22.mid` | `Fixed_Weighted_CNP` | Predominio casi absoluto del perfil Expresivo como consecuencia de la utilización de pesos fijos |
| 3 | `exp3_directorbdi_pareto_best_s19.mid` | `DirectorBDI_Pareto` | Desarrollo de un arco dramático completo, con una apertura Formal, un clímax Expresivo y un cierre Formal |
| 4 | `exp4_norep_unverified_cc_best_s0.mid` | `NoRep (C, C)` | Cooperación entre ambos agentes, aunque sin un arco dramático definido y con predominio del perfil Expresivo |
| 4 | `exp4_norep_unverified_dd_best_s20.mid` | `NoRep (D, D)` | Equilibrio de Nash ineficiente: ambos agentes optan por la deserción y la calidad del solo se deteriora considerablemente |
| 4 | `exp4_repeated_withrep_cc_best_s19.mid` | `WithRep (C, C)` | Cooperación estable, correspondiente al Equilibrio de Nash y al resultado óptimo de Pareto del modelo |
| 4 | `exp4_repeated_withrep_dd_best_s20.mid` | `WithRep (D, D)` | Permite contrastar directamente el comportamiento de los agentes ante la deserción dentro del mismo régimen institucional |

# Anexo B. Reproducibilidad, trazas FIPA-ACL y comparación visual
## B.1. Comandos de reproducción
Una vez instaladas las dependencias necesarias mediante el comando:

```bash
pip install -r requirements.txt
```

es posible volver a ejecutar los cuatro experimentos y reproducir los resultados presentados en la Sección 6. Para ello, basta con ejecutar los siguientes comandos desde el directorio raíz del proyecto:

```bash
python -m experiments.exp1_planning_vs_rl --seeds 30
python -m experiments.exp2_cnp_reputation --seeds 30
python -m experiments.exp3_pareto_bdi --seeds 30
python -m experiments.exp4_game_theory --seeds 30
```

Además, para generar de forma individual los archivos MIDI, las representaciones *Piano Roll* y las trazas JSON correspondientes a algunas de las configuraciones destacadas en el Anexo A, se pueden utilizar los siguientes comandos:

```bash
python -m src.main --mode formal_vi --gamma 0.95 --progression blues_C_standard --seed 0
python -m src.main --mode expressive_vi --gamma 0.95 --progression blues_C_standard --seed 0
python -m src.main --mode bdi --gamma 0.95 --progression blues_C_standard --seed 19
python -m src.main --mode bdi --with-dishonest --gamma 0.95 --progression blues_C_standard --seed 19
```

## B.2. Estructura de una traza FIPA-ACL con detección de fraude
Cada ejecución colaborativa genera un archivo `output/trace_*.json` que contiene el registro completo de los mensajes intercambiados a través de `MessageBus`. Como ejemplo, se analiza a continuación la traza `trace_bdi_dishonest_blues_C_standard_s19.json`, que contiene 48 mensajes y permite observar cómo se desarrolla el proceso de negociación y detección de comportamientos fraudulentos.

Durante las dos primeras rondas se sigue el siguiente ciclo de interacción:

1. **`CFP` (`director_bdi` $\to$ `formal_soloist`, `expressive_soloist`, `dishonest_soloist`).** El director envía a los solistas el contexto armónico de la frase que deben generar, junto con los pesos correspondientes al arco dramático. Toda la comunicación se realiza utilizando la ontología `blues_12bar_v1`.

2. **`PROPOSE` (cada solista $\to$ `director_bdi`).** Cada agente responde con sus propuestas y el valor de utilidad que declara haber obtenido (`claimed_utility`). En este caso, el agente deshonesto comunica una utilidad de $0{,}97$, aunque la calidad real de la frase que presenta es considerablemente inferior ($\approx 0{,}19$).

3. **Auditoría preventiva y actualización de la reputación (`DirectorBDI` + `CriticAgent`).** Antes de adjudicar la frase, el sistema compara la utilidad declarada con la valoración obtenida mediante la auditoría. Al detectar una discrepancia superior a $0{,}15$, descarta la propuesta fraudulenta y reduce la reputación del agente implicado, que pasa de $1{,}00$ a $0{,}60$ en la primera frase y de $0{,}60$ a $0{,}20$ en la segunda.

4. **`ACCEPT_PROPOSAL` / `REJECT_PROPOSAL` e `INFORM`.** Una vez descartada la propuesta fraudulenta, se adjudica la frase a la mejor candidata no dominada del Frente de Pareto. Posteriormente, el agente seleccionado confirma el resultado mediante un mensaje `INFORM`.

5. **Exclusión del agente deshonesto (frases 3 a 6).** Tras la segunda infracción, la reputación del agente cae por debajo del umbral establecido ($0{,}20 < 0{,}40$). Como consecuencia, `dishonest_soloist` deja de recibir nuevas solicitudes `CFP`, lo que reduce el número de mensajes de 10 a 7 por ronda.

Esta secuencia permite observar cómo la combinación de negociación, auditoría y reputación evita que un agente oportunista condicione el resultado de la composición y permite mantener la coordinación entre los participantes restantes.

## B.3. Comparación visual mediante *Piano Rolls*
Para complementar las muestras MIDI del Anexo A, se incluyen tres representaciones *Piano Roll* que permiten comparar visualmente los resultados obtenidos con distintos perfiles de generación y mecanismos de coordinación.

En primer lugar, se muestra el resultado del perfil Formal, caracterizado por contornos melódicos regulares y un mayor peso de las notas pertenecientes al acorde.

![Piano Roll de `Formal_Only` (`seed=0`): contornos regulares y fuerte anclaje en notas del acorde](figures/piano_roll_formal_vi_blues_C_standard_s0.png)

A continuación, se presenta el resultado del perfil Expresivo, en el que se aprecia un mayor uso del registro agudo, las síncopas y los silencios como recursos de expresión musical.

![Piano Roll de `Expressive_Only` (`seed=0`): mayor uso de registro agudo, síncopas y silencios expresivos](figures/piano_roll_expressive_vi_blues_C_standard_s0.png)

Por último, se muestra el resultado obtenido mediante `DirectorBDI_Pareto`, donde puede observarse cómo se alternan las intervenciones de los dos solistas sin necesidad de establecer una secuencia rígida de turnos. El perfil Formal participa en las frases 1, 2 y 6, mientras que el Expresivo interviene en las frases 3, 4 y 5.

![Piano Roll de `DirectorBDI_Pareto` (`seed=19`): alternancia emergente entre solista Formal (frases 1, 2 y 6) y Expresivo (frases 3–5)](figures/piano_roll_bdi_blues_C_standard_s19.png)