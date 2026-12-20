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
TO-DO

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