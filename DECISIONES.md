# Decisiones

Aquí se apuntan las decisiones de diseño del proyecto y las que hemos ido tomando al investigar las fuentes y descubrir cómo vienen los datos (un formato raro, una fila que se pierde, una fuente que ya no se actualiza). Cada una lleva la fecha y el porqué, para que haya trazabilidad. Si algo falla o hay que cambiarlo, se sabe de dónde viene.

Las decisiones de la exploración (F0) se revisaron en la puesta en común del 06/11.

## Diseño y alcance

| Fecha | Decisión | Por qué |
|---|---|---|
| 16/10/2026 | Tema de emprender siendo joven en España frente a Europa | Hay varias fuentes abiertas y la pregunta es clara |
| 16/10/2026 | Explorar todas las columnas y quitar del diseño lo que no tenga datos. La IA entra solo como atributo de la empresa | Lo comentamos con el profesor en la reunión del 16/10 y nos lo recomendó |
| 23/10/2026 | Un solo hecho, EMPRENDIMIENTO, con dimensiones Territorio, Año, Sector y Perfil (el 06/11 se propone dejar Sector para la v2) | Después de comentarlo con la profesora Pilar el 23/10, empezamos por un diseño más sencillo y lo ampliamos solo si hay datos |
| 23/10/2026 | Pentaho para toda la ETL y Python solo justificado | Pentaho es obligatorio en la práctica |
| 23/10/2026 | Dos BD en MySQL, `staging` y `almacen` | Lo elegido se carga primero en una BD intermedia |
| 30/10/2026 | Usar a la vez el GEM por persona y el GEM por país, integrados por Territorio y Año, con 2019-2022 como periodo común de partida | Al comentarlo con la profesora Pilar vimos que había que integrarlos. Los datos por persona acaban en 2022 y no tiene sentido interpolar cuatro años |
| 30/10/2026 | Python solo para pasar el `.sav` del GEM a CSV | Pentaho no lee ficheros `.sav`. Se lo planteamos a la profesora Pilar y le pareció bien |
| 30/10/2026 | En la limpieza se filtra Europa y se quita el resto de países | La pregunta compara España con Europa |
| 05/11/2026 | Alargar el análisis hasta 2025-2026 con fuentes que tengan datos reales, sin interpolar | Lo sugirió la profesora el 30/10 |
| 05/11/2026 | No usar los indicadores *Doing Business* del Banco Mundial (días y coste de abrir una empresa) | El Banco Mundial cerró ese informe en 2021 |
| 27/11/2026 | P1 pasa de «¿…que en la UE?» a «¿…que en otros países de la UE?». España se compara con los 9 países, y la UE-27 entera solo se usa en las medidas de Eurostat (autoempleo y pobreza) | Al revisar el A1 vimos que la pregunta prometía algo que el almacén no tiene. El GEM no publica una media europea, así que la TEA de `EU27` está vacía. Hacer nosotros la media de los 9 no sería la UE, porque faltan 18 países y habría que ponderar por población |
| 08/12/2026 | La P1 se responde solo con la TEA joven que calculamos desde el GEM por persona, de 2015 a 2022. La TEA que publica el GEM por país (hasta 2025) se queda en el almacén para comprobar la nuestra | La publicada es de 18 a 64 años y no tiene un valor joven, así que no responde a una pregunta sobre jóvenes. Alargar la P1 a 2025 con ella mezclaría dos medidas distintas, y la profesora nos dijo el 30/10 que el análisis se reduce a los años con datos |

## Diseño del almacén y limpieza (propuesta del 06/11)

Salen del diseño conceptual, que se hizo después de explorar los datos porque la profesora explicó que el almacén marca qué campos hacen falta. El detalle de cada bloque está en su `pentaho/evidencias/bloque-N.md`. Se aplicaron al hacer los cuatro bloques y se enseñaron a la profesora el 13/11. Lo que cambió después está en «Limpieza por bloques y unificación».

| Fecha | Decisión | Por qué |
|---|---|---|
| 06/11/2026 | Diseñar el almacén antes de seguir limpiando y sacar de él las columnas de cada fuente | Después de hablarlo con la profesora Pilar, vimos que el almacén marca los requisitos del CSV |
| 06/11/2026 | Preguntas de la v1 P1, P3, P4 y P5. P6, P7 y P2 pasan a la v2 | P3 es la pregunta del tema y `ilc_iw01` la cubre hasta 2025. El sector solo viene en el GEM de 2020 y P2 cuenta empresas, no personas |
| 06/11/2026 | El periodo pasa de 2019-2022 a 2015-2025. Comparamos España con los 9 países de la UE que tienen el GEM por persona los 8 años, de 2015 a 2022, y Eurostat y el GEM por país llegan hasta 2025 | El GEM por persona mundial tiene datos reales desde 2015, así que el periodo común del 30/10 se amplía sin inventar ningún año. La ampliación hasta 2025 es la del 05/11 |
| 06/11/2026 | Una fila del hecho es un país × año × perfil (sexo y grupo de edad), con totales (`total`, `todos`) como perfiles | Eurostat solo da datos por país. Las tasas no se suman, así que los totales se guardan hechos |
| 06/11/2026 | Joven = 20-29, adulto = 30-64 y todos = 18-64 (el 13/11, todos pasa a 20-64 en `lfsa_egaps`, ver más abajo) | Es el único tramo joven común a todas las fuentes. En `ilc_iw01`, los autónomos de 20-24 están vacíos en 59 de 121 filas y los de 20-29 en 11 |
| 06/11/2026 | Dimensiones Territorio, Tiempo y Perfil, y 8 medidas (TEA calculada y publicada, encuestados, autónomos, ocupados, tasa de autoempleo y riesgo de pobreza de autónomos y asalariados) | Lo más sencillo que responde las 4 preguntas y cubre las 7 tareas del Apartado 4 |
| 06/11/2026 | Los autónomos jóvenes salen de `yth_empl_040` y no de sumar tramos de `lfsa_egaps` | Dan el mismo número (España 2024, 63,0 mil mujeres en las dos), pero `yth_empl_040` tiene 5 vacíos y sumando los tramos de `lfsa_egaps` salen 58. Es la evidencia de la tarea de redundancia |
| 06/11/2026 | Cuatro bloques de limpieza con 16 criterios comunes, y cada uno escribe un CSV en `datos/limpios/` con el mismo formato largo | La profesora pidió criterios comunes y un CSV unificado. Con el mismo formato el paso de unión junta los bloques sin errores |
| 06/11/2026 | La limpieza se reparte en cuatro bloques, uno por persona: 1 (GEM por persona), 2 (riesgo de pobreza, Tiempo y Perfil), 3 (autoempleo) y 4 (GEM por país y Territorio). El reparto está en el [README](README.md#reparto-del-trabajo) | Cada bloque es una fuente, así que se puede limpiar por separado y unir al final |
| 06/11/2026 | Cada bloque apunta sus tareas y decisiones en `pentaho/evidencias/bloque-N.md`, y solo toca sus archivos. Las decisiones se pasan aquí al juntar los bloques | Si los cuatro escriben en el mismo archivo, las ramas chocan al juntarlas |
| 06/11/2026 | Cada bloque mira sus atípicos con un gráfico de caja y uno de líneas por año, y escribe la decisión | Al comentarlo con la profesora Pilar, nos recomendó al menos un par de visualizaciones y dejar la decisión escrita |
| 06/11/2026 | Orden de trabajo. Primero cada uno su `.ktr` hasta el 12/11, el 13/11 el CSV unificado entre todos y después el diseño lógico y físico | No se puede cargar el almacén sin el CSV unificado |

## Limpieza por bloques y unificación (13/11)

Lo que se decidió al juntar los cuatro bloques y al unificarlos en `f2_unificar`. Las decisiones propias de cada bloque, con su porqué, están en su `pentaho/evidencias/bloque-N.md`, y las de la unificación en [`pentaho/evidencias/f2.md`](pentaho/evidencias/f2.md).

| Fecha | Decisión | Por qué |
|---|---|---|
| 13/11/2026 | En el bloque 3, `todos` es `Y20-64` y no `Y15-64`. `perfil.csv` lleva una columna `nota_edad` que dice que `todos` es 18-64 en el GEM e `ilc_iw01` y 20-64 en `lfsa_egaps` | Perfil es una dimensión común y no puede significar dos edades. `lfsa_egaps` no tiene 18-64, e `Y20-64` no tiene vacíos y es justo joven + adulto |
| 13/11/2026 | El bloque 3 valida que joven + adulto = todos, con una tolerancia de 0,5 miles | Es una comprobación de consistencia. La tolerancia sale del redondeo a un decimal de Eurostat (348 celdas cuadran, 15 sin dato y 0 que no cuadran) |
| 13/11/2026 | La T6 de los cuatro bloques calcula los límites de 1,5 × RIC solo con `sexo = total` y marca `atipico` en `nota` sin borrar nada | Una regla de calidad se aplica igual en todo el flujo. Mezclando sexos, las diferencias reales entre hombres y mujeres parecen atípicos. Ningún bloque tiene atípicos con esta regla |
| 13/11/2026 | `grafico_caja.py` calcula los percentiles con el método de Pentaho y cada caja va del mínimo al máximo de su país | Antes pintaba atípicos por país y daba límites distintos de los de la T6. Una evidencia tiene que decir lo mismo que el proceso |
| 10/12/2026 | Los dos gráficos de pesos del bloque 1 se rehacen con `scripts/grafico_pesos.py`, que lee los CSV originales del GEM y aplica los filtros de la T1 y la T2 | Las imágenes de antes no salían de ningún script del repositorio y no se podían reproducir. El script da las mismas cifras que la tabla de atípicos de `bloque-1.md` (401.511 pesos, 51.452 atípicos) |
| 13/11/2026 | `territorio.csv` lleva `nombre_en`, `id_wikidata` y `capital`, y Países Bajos es `Q55` y no `Q29999` | El Apartado 5 necesita el identificador, y `Q29999` es el Reino, con las islas del Caribe, mientras que Eurostat y el GEM miden los Países Bajos europeos |
| 13/11/2026 | Luxemburgo solo tiene TEA calculada de 2015 a 2017 | Desde 2018 no trae la edad de nadie, y sin edad no se puede poner en joven, adulto ni en 18-64 |
| 13/11/2026 | `f2_unificar` se hizo entre los cuatro desde un solo equipo, en la rama `unificar` | Un `.ktr` es XML y dos versiones no se pueden mezclar a mano |
| 13/11/2026 | Unir con un *Dummy*, ordenar por la celda y pasar a columnas con *Row denormaliser*, sin agregar. Columnas `_fiable` solo para las 4 medidas de Eurostat | No hay nada que cruzar, solo apilar filas con la misma forma. No hay claves repetidas que agregar |
| 13/11/2026 | Después de pasar a columnas se quitan `tramo_edad`, `unidad`, `fuente` y `nota`. Los cuatro CSV largos se cargarán tal cual en `staging`, el hecho ancho en `almacen`, y un diccionario de medidas en `docs/` dirá la fuente, el tramo y la unidad de cada una | El *Row denormaliser* las deja pasar con el valor de una sola fila de la celda, y eran falsas. Así no se pierde de dónde sale cada dato (trazabilidad) |
| 13/11/2026 | La T7 de `f2` compara la TEA calculada con la publicada con un margen de una décima. Cuadran 67 de 75 | El GEM publica con un decimal, así que una diferencia menor es más pequeña que la precisión de la fuente |
| 13/11/2026 | Las 8 TEA que no cuadran se explican y no se corrigen. En 7 el GEM cuenta a las personas sin edad y nosotros no (con su regla cuadran 74 de 75). Alemania 2019 queda como dato sin explicación | Contar a los que no tienen edad metería en «todos» a gente que quizá no tiene de 18 a 64 años. Comprobado con `scripts/explicar_tea.py` |
| 13/11/2026 | La bajada de la pobreza de los autónomos jóvenes de España en 2025 (22,7 % a 10,4 %) no es un atípico | Está dentro de los límites de la T6 y Eurostat no le pone ninguna bandera |
| 19/11/2026 | El *Set variables* del job guarda solo la carpeta del job (`DIR_PENTAHO`) y las rutas de los CSV se quedan dentro de cada `.ktr` | Así se cumple lo que enseñó la profesora (la ruta se escribe una vez) sin tocar los cinco `.ktr`, que ya estaban validados y son de cada uno. Pasar todas las rutas a variables obligaba a cambiarlos y validarlos de nuevo |

## Almacén y carga en MySQL (19/11 y 20/11)

Lo que se decidió al crear las bases y probar la carga. El detalle, con los problemas y cómo se resolvieron, está en [`pentaho/evidencias/f3.md`](pentaho/evidencias/f3.md).

| Fecha | Decisión | Por qué |
|---|---|---|
| 19/11/2026 | Dos bases, `staging` (los cuatro CSV largos tal cual) y `almacen` (la estrella), con claves naturales en el hecho | Se conserva de dónde sale cada número, y el hecho se carga sin buscar identificadores |
| 19/11/2026 | Los nombres de tabla y los datos de la conexión son variables de `f3_cargar.ktr` (hoy `f3_cargar_staging.ktr` y `f4_cargar_almacen.ktr`), y el hecho espera a las dimensiones con *Block this step until steps finish* | Un nombre se cambia en un solo sitio, y en una transformación los pasos van en paralelo |
| 20/11/2026 | La carga se monta y se prueba en un solo portátil, con MySQL 8.4 | Es el que tiene Pentaho y el job funcionando, y se prueba una vez en el mismo sitio |
| 20/11/2026 | Las tablas mantienen los prefijos `stg_`, `dim_` y `hecho_` | Es la convención de clase (Taller 2) y deja ver el papel de cada tabla |
| 20/11/2026 | Pentaho entra con un usuario `apd` que solo tiene permisos sobre `staging` y `almacen` (`sql/crear_usuario.sql`) | Mínimo privilegio. Si la contraseña se filtra, solo se exponen las dos bases del trabajo |
| 20/11/2026 | La contraseña va en `~/.kettle/kettle.properties` de cada ordenador y `DB_PASS` deja de ser un parámetro del `.ktr` | No llega al repositorio, vale para Spoon, el job y `kitchen.sh`, y un parámetro vacío tapaba la variable de `kettle.properties` |
| 27/11/2026 | Para relanzar la carga sin duplicar, el job ejecuta antes de `f3` una entrada SQL que borra con `DELETE` el hecho y después las tres dimensiones. Probado con dos ejecuciones seguidas de `kitchen.sh` | Solo borra datos, no toca la estructura y todo queda dentro de Pentaho. Es el orden de las claves foráneas al revés. La otra opción, recrear las bases con los scripts de `sql/`, rehacía la estructura en cada carga |
| 27/11/2026 | El almacén se carga leyendo de `staging` con *Table input*, y no de los CSV. La carga se parte en `f3_cargar_staging` (CSV → `staging`) y `f4_cargar_almacen` (`staging` → `almacen`), y el vaciado del almacén pasa a ir entre las dos. `staging` gana cuatro tablas (las tres dimensiones y el hecho ancho) | Antes `f3` escribía en las dos bases a la vez, así que `staging` era una copia al lado y no el paso previo que pidió la profesora. Además ningún paso leía de una BD, y el enunciado lo pide. Son dos transformaciones porque dentro de una los pasos arrancan a la vez y la lectura podría adelantarse. Descartamos montar el hecho con SQL desde las tablas largas, porque repetía lo que ya hace `f2_unificar`. Probado con dos ejecuciones seguidas, y el hecho sale idéntico al CSV |
| 27/11/2026 | Las cuatro tablas nuevas de `staging` entran también en el modelo de Workbench (`sql/modelo_almacen.mwb`), sin claves, igual que las otras cuatro | El modelo y el script tienen que contar lo mismo. Comprobamos tabla a tabla que coinciden columnas, tipos y nulos |
| 27/11/2026 | Territorio no tiene jerarquía. UE-27 es un territorio agregado (`es_agregado` = `si`), no un nivel por encima de los países | En el conceptual del 06/11 pusimos País → UE-27, pero los 10 países no suman la UE (968,4 mil autónomos jóvenes en 2024 frente a 2.084,7 mil de la UE). Un nivel de jerarquía tiene que poder salir de agregar el de abajo |

## Atípicos con varias variables (20/11)

Análisis opcional con los algoritmos del Tema 6. El detalle, con la sensibilidad a los parámetros y la tabla por tipo, está en [`pentaho/evidencias/atipicos.md`](pentaho/evidencias/atipicos.md).

| Fecha | Decisión | Por qué |
|---|---|---|
| 19/11/2026 | Una fila por país y año de los jóvenes (`sexo = total`), 2015-2022, con TEA calculada, tasa de autoempleo y pobreza de autónomos escaladas con Z-score. Las filas con vacíos se quitan y no se rellenan (quedan 70 de 88) | Responde a la pregunta del trabajo con una medida de cada fuente. Un valor inventado podría crear o tapar un atípico |
| 19/11/2026 | DBSCAN con `eps=1.15` en vez del 0,5 de clase, elegido con el gráfico k-distancia | Con 0,5 sale como ruido el 93 % de las filas |
| 20/11/2026 | Isolation Forest y LOF con los parámetros de clase (LOF con `n_neighbors=20` y no 10) | El 10 no tenía un motivo escrito. El núcleo de atípicos no cambia |
| 20/11/2026 | Solo se dan por firmes las marcas de dos o tres métodos (PL 2022, PL 2016 y SK 2020), y cada una se clasifica con los tipos de clase sin borrar ni corregir nada del hecho | Con 70 filas, las marcas de un solo método cambian con los parámetros |

## Exploración de fuentes (F0)

Cómo hemos buscado, guardado y documentado las fuentes.

| Fecha | Decisión | Por qué |
|---|---|---|
| 30/10/2026 | Cada uno sube lo que encuentra a `datasets_raw/<nombre>/`, sin *pull request*, y se pone en común antes de decidir qué fuentes se quedan | Ir rápido mientras se explora |
| 05/11/2026 | Cada fuente se descarga con un script y se guarda tal cual, sin tocarla | Cualquiera puede volver a bajarla. El enunciado pide un repositorio reproducible |
| 05/11/2026 | Cada fuente lleva una ficha con qué trae cada fichero, los años, las columnas, la licencia y los problemas detectados | Sirve para elegir fuentes y para el Apartado 2 |
| 05/11/2026 | Los ficheros de más de 45 MB no se suben y se bajan con su script | GitHub avisa a partir de 50 MB y rechaza a partir de 100 MB |
| 06/11/2026 | El GEM por persona de 2015 a 2022 con todos los países entra como `gem_aps_persona_mundo/` y sus CSV no se suben | Cada CSV pesa entre 118 y 179 MB. Cómo conseguirlos está en `fichas/gem_aps.md` |

## Pentaho

Decisiones que salieron al abrir cada fuente en Spoon y ver qué fallaba.

| Fecha | Decisión | Qué descubrimos o por qué |
|---|---|---|
| 05/11/2026 | Un `.ktr` de exploración por fuente, con un paso de lectura por fichero y sin unir nada | Al abrir una fuente se ven todas sus tablas y cada paso se comprueba por separado |
| 05/11/2026 | Rutas relativas con `${Internal.Entry.Current.Directory}` | Los `.ktr` abren igual en el ordenador de cualquiera |
| 05/11/2026 | En la exploración todo se lee como texto (String), salvo la Seguridad Social | Explorar es ver los datos tal cual. Con tipos, valores como `-` o `3.360,5` paran la lectura antes de verlos. Los tipos se fijan al limpiar |
| 05/11/2026 | Los campos se escriben a mano cuando el fichero trae líneas de título antes de la cabecera | *Get Fields* toma siempre la primera línea como cabecera y salía una sola columna |
| 05/11/2026 | Seguridad Social con *Text file input*, codificación ISO-8859-1, formato `mixed` y 2 líneas de cabecera | Con 3 líneas se perdía la primera fila de datos sin dar error, porque con *No empty rows* la línea vacía no cuenta como cabecera |
| 05/11/2026 | Excel del Ministerio con el motor *POI Streaming* | Con el motor normal las 19 comunidades autónomas salían vacías sin dar error |
| 05/11/2026 | En el Excel del Ministerio se leen todos los grupos de edad y se quitan las columnas vacías ya en la exploración | Con todos los grupos se valida que la suma da el total y se compara a los jóvenes con el resto |
| 05/11/2026 | Los nombres de campo que empiezan por número llevan un prefijo (`edad_16_25`) | Un nombre que empieza por número da problemas en MySQL |
| 05/11/2026 | Cada `.ktr` se valida contando filas con `validar_ktr.py`, que compara lo que lee Pentaho con lo que tiene el fichero | Pentaho puede perder filas sin avisar, como pasó con la Seguridad Social y el Ministerio |
| 06/11/2026 | Un `.ktr` que junta los siete años del GEM por persona en una tabla, quedándose con 14 columnas y quitando el sufijo del año a sus nombres | Así se compara la misma pregunta año a año. En 2018 el sufijo es `18` y en el resto `yy` |
| 06/11/2026 | En `GEM_unificar_anios.ktr` (hoy `f1_limpiar_gem_persona.ktr`), la carpeta de los CSV (`DATA_DIR`) pasa a ser una ruta relativa por defecto | Antes apuntaba a `C:/RUTA/A/Datasets` y había que cambiarla en cada ordenador |
| 06/11/2026 | La salida de `GEM_unificar_anios.ktr` va a `datos/intermedios/`, que no se sube | Antes se escribía junto a los CSV originales. `datos/originales/` solo guarda las fuentes tal cual |
| 06/11/2026 | En `GEM_unificar_anios.ktr`, `weight` se lee como texto | En 2021 hay 42 pesos en notación científica (`1.22e-15`). Con el formato `#.#` la salida se paraba a las 790.333 filas, de 1.201.481. Es la misma regla de leer todo como texto en la exploración |
| 27/11/2026 | El job consulta Wikidata por SPARQL con una entrada *HTTP*, guarda la respuesta en `datos/intermedios/` y solo la copia a `datos/originales/wikidata/` si ha ido bien. Si no hay red, avisa en el log y sigue con la copia guardada | El enunciado pide conectar con servicios web y solo leíamos ficheros. La entrada *HTTP* deja el fichero vacío cuando falla, y escribiendo directamente en `originales` una caída de Wikidata nos habría borrado la copia buena. Va en el job para no tocar el `.ktr` del bloque 4, que ya estaba validado |
| 27/11/2026 | Si el job deja `paises_europa.csv` modificado en `git status`, no se sube sin revisarlo. Se mira el `git diff`, se decide en grupo y, si no se acepta, se vuelve a la copia con `git checkout -- datos/` | Lo vimos al revisar la PR #16. La consulta escribe lo que tenga Wikidata ese día, y un cambio ahí puede mover `territorio.csv` sin que nadie lo decida. Así cada cambio de los datos queda decidido y con fecha en el historial |

## Repositorio

| Fecha | Decisión | Por qué |
|---|---|---|
| 05/11/2026 | README centrado en lo que pide el enunciado (resumen, fuentes con licencia, apartados, reproducción, licencia y referencias) | El Apartado 8 puntúa justo eso y da contexto común al grupo |
| 06/11/2026 | Acabada la puesta en común, se quitan las carpetas con nombre de `datasets_raw/` y todo se ordena por fuente. Los datos van a `datos/originales/<fuente>/`, las fichas a `fichas/`, los scripts a `scripts/` y los `.ktr` a `pentaho/`. | Es la estructura del README desde el principio. Con todo por fuente se encuentra cualquier dato sin saber quién lo subió. Después de mover se validaron otra vez los 14 `.ktr` (73 pasos, sin errores) |
| 06/11/2026 | El `.gitignore` deja fuera solo los ficheros de más de 45 MB, uno a uno, en vez de todos los CSV de `datos/originales/` | Con la regla anterior no se habría subido ninguna fuente, y la decisión del 05/11 es subir las de menos de 45 MB |
| 27/11/2026 | El README y estas decisiones dejan de mandar a las guías del grupo en PDF. Se quedan en `docs/` como foto de su fecha | Estaban desfasadas. Lo que vale está aquí, en las evidencias de `pentaho/` y en el diccionario de medidas, que se mantienen al día |
| 01/12/2026 | Licencia MIT para el código y CC BY 4.0 para la documentación, la memoria y los datos elaborados por nosotros. Los datos originales mantienen la de su fuente | Lo comentamos con el profesor Gustavo. CC BY 4.0 deja reutilizar los datos y obliga a citar a quien los preparó, y para el código es más habitual MIT. Está en el [README](README.md#licencia) y en `LICENSE` |
| 07/12/2026 | El GEM por persona (fichero mundial, 2015-2022) se baja con `scripts/descargar_gem_aps.py` desde la web del GEM, sin registro, y se pasa a CSV sin tocar ningún valor | Era la única fuente del job que no tenía script. Con él, el trabajo se rehace desde cero en un ordenador nuevo, y lo comprobamos así el 07/12 |

## Alcance y tripletas con schema.org (27/11)

Lo que se decidió al cerrar el alcance y al preparar el Apartado 5 con lo que hablamos con el profesor Gustavo al enseñarle nuestra propuesta. El detalle está en la [guía del A5](docs/guia_a5_03-12.pdf).

| Fecha | Decisión | Por qué |
|---|---|---|
| 27/11/2026 | La P4 se responde por países, con los 10 y la UE-27. No entra la comunidad autónoma | Las fuentes con comunidades solo traen España y no se pueden comparar con Europa. Pedirían otra dimensión, otra limpieza y otra carga a dos semanas de la entrega |
| 27/11/2026 | En el A5 pasamos a tripletas solo el perfil joven (20-29) y 4 medidas (`tasa_autoempleo`, `tea_calculada`, `pobreza_asalariados`, `pobreza_autonomos`) con 3 clases de schema.org, `Country`, `StatisticalVariable` y `Observation`. Salen 1.215 observaciones | Al enseñarle la propuesta al profesor Gustavo, vimos que no hacía falta pasarlo todo y que bastaban dos o tres clases. Así responden P3, P4 y P5 y la P1 para los jóvenes, y salen las dos visualizaciones del A6. La comparación de P1 con toda la población se queda en el almacén |
| 27/11/2026 | Las tripletas se generan con Python y `rdflib` leyendo los CSV del repositorio, con la URI base `https://github.com/NikolasKaplan1/apd-emprendimiento-joven/id/` | Es lo que usa el profesor en su ejemplo, no necesita claves y se repite con un comando. La URI es un identificador, no una página que se pueda abrir |
| 27/11/2026 | Los valores que Eurostat marca como poco fiables pasan a las tripletas con una marca «fiable: false» | Así no se pierde lo que dice la fuente y queda trazable |
| 28/11/2026 | Los cuatro hacemos el A5 por separado con la misma comprobación y nos quedamos con la mejor solución, o con lo mejor de cada una | Así todos entendemos el A5 para la defensa y la decisión se toma comparando resultados |
| 04/12/2026 | La TEA calculada pasa a las tripletas con los 6 decimales que trae el CSV limpio (por ejemplo, 7.663779) y las demás medidas, con 1 o 2. No se redondea. Se explica en el apartado 5 de la memoria | Es el valor que sale de nuestro cálculo con los microdatos del GEM, y la C11 comprueba que la tripleta lleva lo mismo que el CSV. Redondear obligaba a cambiar la limpieza y a volver a generar y comprobar las tripletas a 7 días de la entrega |
| 04/12/2026 | Añadimos un `schema:Dataset` que describe el conjunto (título y descripción en español e inglés, licencia CC BY 4.0, años 2015-2025 y la dirección del repositorio). Lo crean 4 `Person` de la UA (`creator` y `affiliation`), lo publica la UA (`publisher`) y sus fuentes son Eurostat y el GEM (`sourceOrganization`), las tres como `Organization`. Se une a lo demás con `variableMeasured` (las 4 variables) y `spatialCoverage` (los 10 países y la UE). La comprobación pasa a C1 a C16 y el `.ttl`, a 8.368 tripletas | Al revisar el borrador, el profesor Gustavo nos explicó que el `Dataset` es el envoltorio de los datos (quién los hizo, título y licencia) y nos pidió que el modelo relacione la observación con más tipos de cosas, como personas u organizaciones. No ponemos `isPartOf` en cada observación porque schema.org solo lo admite en obras (`CreativeWork`), y `Observation` no lo es |

## Revisión de la profesora del borrador A1-A4 (07/12)

| Fecha | Decisión | Por qué |
|---|---|---|
| 07/12/2026 | La pregunta principal pasa a «¿Cómo es emprender joven en España frente a otros países de la UE, qué riesgos tiene y para quién?» y la P3 a «¿Qué diferencia de riesgo de pobreza hay entre un joven autónomo y uno asalariado?». Antes las dos preguntaban si «compensa» | La profesora nos señaló el 06/12 que no hay forma de medir si compensa con nuestros datos (haría falta saber ingresos, inversión o tiempo de recuperación). Lo que sí medimos es cuánto se emprende (P1 y P4), qué riesgo de pobreza tiene ser autónomo (P3) y para quién (P5), y cada parte de la nueva pregunta corresponde a una de ellas |
| 07/12/2026 | La TEA ponderada se queda, y además tenemos en cuenta cuántos encuestados hay detrás de cada grupo. En el A2 damos el rango (jóvenes de un sexo, de 104 a 2.849 por país y año; España, siempre más de 1.490). En las gráficas del A6, cada TEA lleva su margen de error al 95 %, ±1,96 × √(p(1 − p)/n), calculado en el script de las gráficas con `tea_calculada` y `encuestados`. No cambia el almacén | La profesora nos pidió tener en cuenta el tamaño de las muestras. Con 111 encuestadas, una persona más mueve la TEA casi un punto. Calcularlo en el script evita rehacer el A4, que ya está revisado. La fórmula supone una muestra sin pesos, así que con los pesos del GEM el margen real es algo mayor, y lo diremos en el A6 de la memoria |

## Visualizaciones (A6, 07/12 a 10/12)

| Fecha | Decisión | Por qué |
|---|---|---|
| 07/12/2026 | Hacemos el A6 como el A5: cada uno su propuesta en su rama (`a6-<nombre>`) con la misma guía y las mismas comprobaciones (K1 a K9), y después nos quedamos con lo mejor de cada una | Así los cuatro entendemos el apartado para la defensa y la elección sale de comparar resultados, no de opiniones |
| 08/12/2026 | V1 es un mapa de la tasa de autoempleo joven de 2025, de los dos sexos juntos, en tres tramos redondos (menos del 5 %, del 5 al 10 % y más del 10 %). La UE-27 va en la leyenda | 2025 es el año más reciente y todos los años tienen dato de los 10 países y la UE-27, pero por sexo falta Luxemburgo. Los cortes redondos se entienden sin explicación. La UE-27 no es un país y no tiene un punto propio |
| 08/12/2026 | La bajada de la pobreza de los autónomos jóvenes de España en 2025 (22,7 % a 10,4 %) se deja en la gráfica con una nota, y en el cuaderno se comprueba en el fichero original de Eurostat | Eurostat la publica sin marca, pero es la caída de un solo año, también en el tramo de 25 a 29 (de 21,3 % a 11,7 %), y el de 20 a 24, que va dentro y lleva la marca de poco fiable todos los años, pasa de 30,9 % a 6,0 %. Quitarla sería esconder un dato de la fuente, y dejarla sin nota haría creer en un cambio que no está demostrado |
| 10/12/2026 | Las cuatro propuestas pasan todas las comprobaciones con las mismas cifras. Nos quedamos con un solo cuaderno, `graficos/visualizaciones.ipynb`, que junta lo mejor de las cuatro: la explicación paso a paso, los dos mapas (Wikidata y Folium) con los mismos colores, el enlace que abre el mapa de Wikidata ya dibujado, la gráfica en tres paneles con la distancia sombreada y el puesto de España cada año, la comprobación de la bajada de 2025, las notas al pie con las definiciones y las respuestas calculadas con los datos y guardadas en `graficos/respuestas.md` | Cada propuesta resolvía bien una parte. Un cuaderno, como en el ejemplo del profesor, deja la explicación junto al código y se abre en Binder sin instalar nada. Los paneles de P1 y P5 comparten escala, porque son la misma medida y con escalas distintas la misma distancia parecería distinta |
| 10/12/2026 | En el mapa de Wikidata fijamos los colores con `?rgb` (los mismos de Folium) y Luxemburgo va en una capa gris propia, con su tramo escrito al pulsar el punto | Por defecto Wikidata pone verde y rojo, que se confunden con el daltonismo más común. En Wikidata no se puede cambiar el borde del punto, así que el valor poco fiable solo se puede distinguir con otra capa |

## Lo que se quedó sin hacer

Las dos cosas son de fuentes que no entraron en el almacén, así que no cambian ningún resultado.

- La encuesta SAFE del BCE (financiación de pymes) no se pudo descargar, porque la API devolvía error 503 el 05/11. Serviría para la P8.
- No confirmamos en la metodología del GEM NES la escala de sus notas.
