# Decisiones

Aquí se apuntan las decisiones de diseño del proyecto y las que hemos ido tomando al investigar las fuentes y descubrir cómo vienen los datos (un formato raro, una fila que se pierde, una fuente que ya no se actualiza). Cada una lleva la fecha, el porqué y **quién lo decidió**, para que haya trazabilidad. Si algo falla o hay que cambiarlo, se sabe de dónde viene y a quién preguntar.

Las decisiones de la exploración (F0) que tomó una sola persona se revisan en grupo en la puesta en común del 06/11.

## Diseño y alcance

| Fecha | Decisión | Por qué | Quién lo decidió |
|---|---|---|---|
| 16/10/2026 | Tema de emprender siendo joven en España frente a Europa | Hay varias fuentes abiertas y la pregunta es clara | Grupo |
| 16/10/2026 | Explorar todas las columnas y quitar del diseño lo que no tenga datos. La IA entra solo como atributo de la empresa | Lo indicó el profesor | Profesor |
| 23/10/2026 | Un solo hecho, EMPRENDIMIENTO, con dimensiones Territorio, Año, Sector y Perfil (el 06/11 se propone dejar Sector para la v2) | Lo pidió la profesora. Diseño más sencillo y ampliar solo si hay datos | Profesora |
| 23/10/2026 | Pentaho para toda la ETL y Python solo justificado | Pentaho es obligatorio en la práctica | Profesora |
| 23/10/2026 | Dos BD en MySQL, `staging` y `almacen` | Lo elegido se carga primero en una BD intermedia | Profesora |
| 30/10/2026 | Usar a la vez el GEM por persona y el GEM por país, integrados por Territorio y Año, con 2019-2022 como periodo común de partida | La profesora pidió integrarlos. Los datos por persona acaban en 2022 y ve difícil interpolar cuatro años | Profesora |
| 30/10/2026 | Python solo para pasar el `.sav` del GEM a CSV | Pentaho no lee ficheros `.sav`. La profesora dio el visto bueno | Grupo y profesora |
| 30/10/2026 | En la limpieza se filtra Europa y se quita el resto de países | La pregunta compara España con Europa | Grupo |
| 05/11/2026 | Alargar el análisis hasta 2025-2026 con fuentes que tengan datos reales, sin interpolar | Lo sugirió la profesora el 30/10 | Rares |
| 05/11/2026 | No usar los indicadores *Doing Business* del Banco Mundial (días y coste de abrir una empresa) | El Banco Mundial cerró ese informe en 2021 | Rares |

## Diseño del almacén y limpieza (propuesta del 06/11)

Salen del diseño conceptual, que se hizo después de explorar los datos porque la profesora explicó que el almacén marca qué campos hacen falta. La explicación completa está en [`docs/guia_del_grupo_06-11.pdf`](docs/guia_del_grupo_06-11.pdf). **Pendientes de aprobar por el grupo** y de enseñar a la profesora el 13/11.

| Fecha | Decisión | Por qué | Quién lo decidió |
|---|---|---|---|
| 06/11/2026 | Diseñar el almacén antes de seguir limpiando y sacar de él las columnas de cada fuente | La profesora dijo que el almacén marca los requisitos del CSV | Rares, tras hablar con la profesora |
| 06/11/2026 | Preguntas de la v1 P1, P3, P4 y P5. P6, P7 y P2 pasan a la v2 | P3 es la pregunta del tema y `ilc_iw01` la cubre hasta 2025. El sector solo viene en el GEM de 2020 y P2 cuenta empresas, no personas | Propuesta de Rares |
| 06/11/2026 | Una fila del hecho es un país × año × perfil (sexo y grupo de edad), con totales (`total`, `todos`) como perfiles | Eurostat solo da datos por país. Las tasas no se suman, así que los totales se guardan hechos | Propuesta de Rares |
| 06/11/2026 | Joven = 20-29, adulto = 30-64 y todos = 18-64 | Es el único tramo joven común a todas las fuentes. En `ilc_iw01`, los autónomos de 20-24 están vacíos en 59 de 121 filas y los de 20-29 en 11 | Propuesta de Rares |
| 06/11/2026 | Dimensiones Territorio, Tiempo y Perfil, y 8 medidas (TEA calculada y publicada, encuestados, autónomos, ocupados, tasa de autoempleo y riesgo de pobreza de autónomos y asalariados) | Lo más sencillo que responde las 4 preguntas y cubre las 7 tareas del Apartado 4 | Propuesta de Rares |
| 06/11/2026 | Los autónomos jóvenes salen de `yth_empl_040` y no de sumar tramos de `lfsa_egaps` | Dan el mismo número (España 2024, 63,0 mil mujeres en las dos), pero `yth_empl_040` tiene 3 vacíos en vez de 43. Es la evidencia de la tarea de redundancia | Propuesta de Rares |
| 06/11/2026 | Cuatro bloques de limpieza con 16 criterios comunes, y cada uno escribe un CSV en `datos/limpios/` con el mismo formato largo | La profesora pidió criterios comunes y un CSV unificado. Con el mismo formato el paso de unión junta los bloques sin errores | Propuesta de Rares |
| 06/11/2026 | Germán hace el bloque 1 (GEM por persona), Rares el 3 (autoempleo), y Nikolas y Alejandro se reparten el 2 (riesgo de pobreza, Tiempo y Perfil) y el 4 (GEM por país y Territorio) | Germán ya hizo el `.ktr` del GEM y el bloque 3 es el más delicado | Germán y Rares, falta lo de Nikolas y Alejandro |
| 06/11/2026 | Cada bloque apunta sus tareas y decisiones en `pentaho/evidencias/bloque-N.md`, y solo toca sus archivos. Las decisiones se pasan aquí al juntar los bloques | Si los cuatro escriben en el mismo archivo, las ramas chocan al juntarlas | Propuesta de Rares |
| 06/11/2026 | Cada bloque mira sus atípicos con un gráfico de caja y uno de líneas por año, y escribe la decisión | La profesora pidió al menos un par de visualizaciones y la decisión escrita | Profesora |
| 06/11/2026 | Orden de trabajo. Primero cada uno su `.ktr` hasta el 12/11, el 13/11 el CSV unificado entre todos y después el diseño lógico y físico | No se puede cargar el almacén sin el CSV unificado | Propuesta de Rares |

## Exploración de fuentes (F0)

Cómo hemos buscado, guardado y documentado las fuentes.

| Fecha | Decisión | Por qué | Quién lo decidió |
|---|---|---|---|
| 30/10/2026 | Cada uno sube lo que encuentra a `datasets_raw/<nombre>/`, sin *pull request*, y se pone en común antes de decidir qué fuentes se quedan | Ir rápido mientras se explora | Grupo |
| 05/11/2026 | Cada fuente se descarga con un script y se guarda tal cual, sin tocarla | Cualquiera puede volver a bajarla. El enunciado pide un repositorio reproducible | Rares |
| 05/11/2026 | Cada fuente lleva una ficha con qué trae cada fichero, los años, las columnas, la licencia y los problemas detectados | Sirve para elegir fuentes y para el Apartado 2 | Rares |
| 05/11/2026 | Los ficheros de más de 45 MB no se suben y se bajan con su script | GitHub avisa a partir de 50 MB y rechaza a partir de 100 MB | Rares |
| 06/11/2026 | El GEM por persona de 2015 a 2022 con todos los países entra como `gem_aps_persona_mundo/` y sus CSV no se suben | Cada CSV pesa entre 118 y 179 MB. Cómo conseguirlos está en `fichas/gem_aps.md` | Germán y Rares |

## Pentaho

Decisiones que salieron al abrir cada fuente en Spoon y ver qué fallaba.

| Fecha | Decisión | Qué descubrimos o por qué | Quién lo decidió |
|---|---|---|---|
| 05/11/2026 | Un `.ktr` de exploración por fuente, con un paso de lectura por fichero y sin unir nada | Al abrir una fuente se ven todas sus tablas y cada paso se comprueba por separado | Rares |
| 05/11/2026 | Rutas relativas con `${Internal.Entry.Current.Directory}` | Los `.ktr` abren igual en el ordenador de cualquiera | Rares |
| 05/11/2026 | En la exploración todo se lee como texto (String), salvo la Seguridad Social | Explorar es ver los datos tal cual. Con tipos, valores como `-` o `3.360,5` paran la lectura antes de verlos. Los tipos se fijan al limpiar | Rares |
| 05/11/2026 | Los campos se escriben a mano cuando el fichero trae líneas de título antes de la cabecera | *Get Fields* toma siempre la primera línea como cabecera y salía una sola columna | Rares |
| 05/11/2026 | Seguridad Social con *Text file input*, codificación ISO-8859-1, formato `mixed` y 2 líneas de cabecera | Con 3 líneas se perdía la primera fila de datos sin dar error, porque con *No empty rows* la línea vacía no cuenta como cabecera | Rares |
| 05/11/2026 | Excel del Ministerio con el motor *POI Streaming* | Con el motor normal las 19 comunidades autónomas salían vacías sin dar error | Rares |
| 05/11/2026 | En el Excel del Ministerio se leen todos los grupos de edad y se quitan las columnas vacías ya en la exploración | Con todos los grupos se valida que la suma da el total y se compara a los jóvenes con el resto | Rares |
| 05/11/2026 | Los nombres de campo que empiezan por número llevan un prefijo (`edad_16_25`) | Un nombre que empieza por número da problemas en MySQL | Rares |
| 05/11/2026 | Cada `.ktr` se valida contando filas con `validar_ktr.py`, que compara lo que lee Pentaho con lo que tiene el fichero | Pentaho puede perder filas sin avisar, como pasó con la Seguridad Social y el Ministerio | Rares |
| 06/11/2026 | Un `.ktr` que junta los siete años del GEM por persona en una tabla, quedándose con 14 columnas y quitando el sufijo del año a sus nombres | Así se compara la misma pregunta año a año. En 2018 el sufijo es `18` y en el resto `yy` | Germán |
| 06/11/2026 | En `GEM_unificar_anios.ktr`, la carpeta de los CSV (`DATA_DIR`) pasa a ser una ruta relativa por defecto | Antes apuntaba a `C:/RUTA/A/Datasets` y había que cambiarla en cada ordenador | Rares |
| 06/11/2026 | La salida de `GEM_unificar_anios.ktr` va a `datos/intermedios/`, que no se sube | Antes se escribía junto a los CSV originales. `datos/originales/` solo guarda las fuentes tal cual | Rares |
| 06/11/2026 | En `GEM_unificar_anios.ktr`, `weight` se lee como texto | En 2021 hay 42 pesos en notación científica (`1.22e-15`). Con el formato `#.#` la salida se paraba a las 790.333 filas, de 1.201.481. Es la misma regla de leer todo como texto en la exploración | Rares |

## Repositorio

| Fecha | Decisión | Por qué | Quién lo decidió |
|---|---|---|---|
| 05/11/2026 | README centrado en lo que pide el enunciado (resumen, fuentes con licencia, apartados, reproducción, licencia y referencias) | El Apartado 8 puntúa justo eso y da contexto común al grupo | Rares |
| 06/11/2026 | Acabada la puesta en común, se quitan las carpetas con nombre de `datasets_raw/` y todo se ordena por fuente. Los datos van a `datos/originales/<fuente>/`, las fichas a `fichas/`, los scripts a `scripts/` y los `.ktr` a `pentaho/`. Quién encontró cada fuente queda en `fichas/README.md` | Es la estructura del README desde el principio. Con todo por fuente se encuentra cualquier dato sin saber quién lo subió. Después de mover se validaron otra vez los 14 `.ktr` (73 pasos, sin errores) | Rares |
| 06/11/2026 | El `.gitignore` deja fuera solo los ficheros de más de 45 MB, uno a uno, en vez de todos los CSV de `datos/originales/` | Con la regla anterior no se habría subido ninguna fuente, y la decisión del 05/11 es subir las de menos de 45 MB | Rares |

## Pendiente de decidir en grupo

- Aprobar la propuesta del 06/11 (fuentes, países, preguntas, diseño y bloques de limpieza), de la sección «Diseño del almacén y limpieza».
- Si se añade la comunidad autónoma como dimensión, solo para España.
- El reparto de los apartados.
- La licencia del repositorio. La propuesta es MIT para el código y CC BY 4.0 para la documentación y los datos elaborados.

## Pendiente de hacer

- Germán confirma el enlace de descarga de los CSV del GEM mundial.
- Reintentar la encuesta SAFE del BCE (financiación de pymes). La API devolvía error 503 el 05/11.
- Confirmar la escala de las notas del GEM NES en su metodología.
- Revisar como posible atípico el dato de 2025 de `ilc_iw01` para autónomos jóvenes de España, que cae de 23,8 % a 11,1 % en 16-29 y de 22,7 % a 10,4 % en 20-29. Lo decide el bloque 2 en su tarea de atípicos.
