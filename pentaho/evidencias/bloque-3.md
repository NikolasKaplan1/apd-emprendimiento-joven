# Bloque 3 · Autoempleo

**Quién lo hace.** Rares Andrei Mocanu

## Qué responde este bloque

Este bloque saca cuántos autónomos hay, cuántas personas trabajan y qué parte de ellas son autónomas, en España, en otros nueve países europeos y en la media de la UE-27, de 2015 a 2025. Con eso respondemos a las preguntas P4 (cuánto autoempleo joven hay y dónde) y P5 (si hay diferencias entre hombres y mujeres).

## De dónde salen los datos

Uso dos tablas de Eurostat que ya estaban en `datos/originales/eurostat/`.

| Fichero | Qué trae | Para qué lo uso |
|---|---|---|
| `lfsa_egaps.csv` | Personas que trabajan, por tipo de trabajo (`wstatus`), sexo, tramo de edad de 5 años, país y año, en miles | Los ocupados (`EMP`) de todas las edades y los autónomos (`SELF`) adultos y de 15 a 64 años |
| `yth_empl_040.csv` | Autónomos jóvenes por sexo, edad, nivel de estudios, país y año, en miles | Los autónomos jóvenes de 20 a 29 años |

## Por qué por país, por qué estos 10 países y qué es la UE-27

**Por qué por país.** Eurostat no da datos de personas sueltas, solo cifras ya contadas para cada país, año, sexo y edad. Por eso la unidad más pequeña que podemos tener en todo el proyecto es un país en un año para un perfil (sexo y grupo de edad). Así está diseñado el almacén (decisión del 06/11 en `DECISIONES.md`). Todos los bloques sacan sus datos al mismo nivel para que luego se puedan juntar en una sola fila.

**Por qué estos 10 países.** La pregunta del trabajo compara España con Europa. Para medir cuánta gente emprende por sexo y edad, la única fuente es la encuesta del GEM por persona, y solo llega hasta 2022. Para comparar año a año hace falta que cada país esté todos los años, y en la UE solo hay 10 que aparecen en la encuesta los 8 años de 2015 a 2022. Lo comprobé mirando qué países salen en cada uno de los 8 ficheros del GEM.

| Código | País |
|---|---|
| `ES` | España |
| `DE` | Alemania |
| `NL` | Países Bajos |
| `PL` | Polonia |
| `SE` | Suecia |
| `SK` | Eslovaquia |
| `SI` | Eslovenia |
| `HR` | Croacia |
| `GR` | Grecia |
| `LU` | Luxemburgo |

Otros países se quedan fuera por un solo año sin encuesta. Por ejemplo, a Italia le falta 2022, a Chipre 2015 y a Letonia 2018. Eurostat sí tiene todos los países, pero en todos los bloques usamos la misma lista, porque si no, los datos de un bloque no tendrían con qué cruzarse en los otros. Es el criterio común C1.

**Qué es la UE-27.** Es la Unión Europea entera, con los 27 países que la forman desde que salió el Reino Unido en 2020. Eurostat la llama `EU27_2020` y calcula todos los años, también los anteriores a 2020, con esos mismos 27 países, así que la serie se puede comparar de 2015 a 2025. En el CSV la llamamos `EU27`. No es la suma de nuestros 10 países. En los miles es el total de los 27, por ejemplo 2.084,7 mil autónomos jóvenes en 2024, mientras que nuestros 10 países suman 968,4 mil. En la tasa es la tasa de toda la UE junta, y no la media de las tasas de cada país. Sirve como referencia para ver si España está por encima o por debajo de Europa. Solo la tiene Eurostat (el GEM no da una cifra europea), y por eso aparece en este bloque y en el 2 pero no en los del GEM.

## Qué sale

El fichero `datos/limpios/autoempleo.csv`, con **3.267 filas** en el formato largo común (criterio C11). Hay una fila por cada país, año, sexo, grupo de edad e indicador. Son 11 territorios, 11 años, 3 sexos y 3 grupos de edad, que dan 1.089 combinaciones, y cada una tiene tres indicadores.

| Indicador | Qué es | Unidad |
|---|---|---|
| `autonomos_miles` | Personas que trabajan por su cuenta | miles |
| `ocupados_miles` | Personas que trabajan, por cuenta propia o ajena | miles |
| `tasa_autoempleo` | De cada 100 personas que trabajan, cuántas son autónomas | % |

Por ejemplo, en España en 2024 había 179,1 mil autónomos de 20 a 29 años y 2.993,0 mil jóvenes trabajando, así que la tasa es 179,1 ÷ 2.993,0 × 100 = **5,98 %**.

## Cómo lo he hecho, paso a paso

Todo está en `pentaho/f1_limpiar_autoempleo.ktr`, que se ejecuta de una tirada. Cada paso empieza por la tarea que cumple (T1 a T7) o por el criterio común que aplica (C11, C14, C15), así en Spoon se ve para qué sirve cada uno. En el lienzo (`bloque-3/p3_lienzo.png`) cada fila es una fase.

**1. Leer y quedarme con lo que necesito (filas 1 y 2 del lienzo).** Leo los dos ficheros como texto y quito las columnas que tienen el mismo valor en todas las filas. Luego filtro con un *Filter rows* por cada condición, para ver cuántas filas quita cada una.

| Paso | Qué hace | Filas antes → después |
|---|---|---|
| `leer_lfsa_egaps` | Lee el fichero entero | 340.087 líneas con la cabecera → 340.086 filas |
| `T3 quitar columnas lfsa` | Quita `DATAFLOW`, `LAST UPDATE`, `freq`, `unit` y `CONF_STATUS` | 340.086 → 340.086, de 12 columnas a 7 |
| `Filtrar tipo de trabajador` | Solo autónomos (`SELF`) y ocupados (`EMP`) | 340.086 → 83.770 |
| `Filtrar edades` | Los tramos `Y20-24` a `Y60-64` y el total `Y20-64` | 83.770 → 24.058 |
| `Filtrar paises` | Los 10 países y la UE-27 | 24.058 → 7.259 |
| `leer_yth_empl_040` | Lee el fichero entero | 41.260 líneas → 41.259 filas |
| `T3 quitar columnas yth` | Las mismas columnas que en `lfsa_egaps` | 41.259 → 41.259 |
| `Filtrar edad yth` | Solo `Y20-29` | 41.259 → 7.395 |
| `Filtrar estudios yth` | Solo `TOTAL`, que junta todos los niveles de estudios | 7.395 → 1.203 |
| `Filtrar paises yth` | Los 10 países y la UE-27 | 1.203 → 363 |

No filtro los años porque los dos ficheros ya traen solo de 2015 a 2025.

**2. Juntar las dos fuentes.** Antes de unirlas, a cada fila le pongo de qué fuente viene (`Marcar fuente lfsa` y `Marcar fuente yth`). A las de `yth_empl_040` también les pongo `wstatus = SELF`, porque ese fichero solo trae autónomos. Con `T3 igualar campos yth` dejo las dos ramas con las mismas columnas y en el mismo orden, y las junto en `C15 unir lfsa y yth`. Salen 7.259 + 363 = 7.622 filas. Las uno tan pronto para que las dos fuentes pasen por los mismos pasos de limpieza y cada regla esté escrita una sola vez.

**3. Limpieza común (fila 3 del lienzo).** Todas las filas siguen siendo 7.622.

| Paso | Qué hace |
|---|---|
| `T1 corregir paises` | Eurostat llama `EL` a Grecia y `EU27_2020` a la UE. Los paso a `GR` y `EU27`, como en los demás bloques |
| `T1 sexo a palabras` | `M`, `F` y `T` pasan a `hombre`, `mujer` y `total` |
| `T4 grupo de edad` | Crea `grupo_edad`. `Y20-24`, `Y25-29` e `Y20-29` son `joven`, los siete tramos de 30 a 64 son `adulto` e `Y20-64` es `todos` |
| `T2 vacios a nulo` | Si un valor viene como `:`, lo pasa a nulo. En estos ficheros no hay ninguno, pero el paso está por si Eurostat cambia el formato |
| `T2 a numero` | El valor pasa a número y el año a entero. De paso, `geo`, `sex` y `TIME_PERIOD` pasan a llamarse `pais`, `sexo` y `anio` |
| `T2 banderas` | Para cada fila apunta si tiene valor y qué banderas de Eurostat lleva (`b`, `d` o `u`), para poder juntarlas al sumar |

**4. Sumar los tramos de edad.** En `T4 sumar tramos` agrupo por país, año, sexo, grupo de edad, tipo de trabajador y fuente, y sumo los valores. Además cuento cuántos valores no vacíos hay en cada grupo. Salen 2.541 grupos. Después, en `T2 suma incompleta a nulo`, miro si están todos los sumandos (2 tramos en joven, 7 en adulto y 1 en todos). Si falta alguno, la suma queda vacía, porque si no, un hueco daría menos autónomos de los que hay y nadie se daría cuenta. Este paso también escribe la nota con las banderas y pone `fiable = no` si alguna lleva `u`.

**5. Comparar las dos fuentes (fila 4 del lienzo).** Los autónomos jóvenes salen en las dos fuentes, y lo aprovecho para la tarea de redundancia. `T3 separar autonomos jovenes lfsa` aparta los 363 grupos de autónomos jóvenes de `lfsa_egaps`. `T3 comparar yth y lfsa` busca para cada fila de `yth_empl_040` la de `lfsa_egaps` del mismo país, año y sexo. `T3 clasificar` decide si coinciden, y `T3 contar resultados` y `T3 resultado al log` escriben el recuento en el log de Spoon. Los autónomos jóvenes de `lfsa_egaps` no siguen adelante, y en su lugar se quedan los de `yth_empl_040`. Quedan 2.178 filas.

**6. Calcular la tasa y validarla (fila 5 del lienzo).** Ordeno por país, año, sexo y grupo de edad, y con `T4 autonomos y ocupados en columnas` (*Row denormaliser*) paso los autónomos y los ocupados a dos columnas de la misma fila. Salen 1.089 filas. `T4 tasa de autoempleo` calcula `100 × autónomos ÷ ocupados` y la redondea a dos decimales. La tasa se calcula con los números ya sumados, porque una tasa no se puede sumar. `T4 fiabilidad de la tasa` le pone `fiable = no` si sus autónomos o sus ocupados lo llevan. `T7 tasa entre 0 y 100` comprueba que ninguna tasa se sale de ese rango, y lo que fallase iría a `T7 fuera de rango`, que recibe 0 filas.

**6 bis. Comprobar que joven + adulto = todos (fila de abajo del lienzo).** Como `todos` es `Y20-64`, los autónomos y los ocupados de joven y adulto tienen que sumar lo mismo que los de todos. `T7 grupos de edad en columnas` (*Row denormaliser*) pone los tres grupos de cada país, año y sexo en la misma fila (363 filas). `T7 comprobar suma de edades` mira si `joven + adulto − todos` se queda dentro de ±0,5, y `T7 contar suma de edades` y `T7 suma de edades al log` escriben el recuento en el log. La tolerancia sale del redondeo de Eurostat. Cada valor viene con un decimal, así que puede desviarse hasta 0,05. El adulto suma siete tramos (hasta 0,35), el joven dos (0,1) y el todos uno (0,05), y en total no puede pasar de 0,5.

**7. Buscar atípicos.** Con la tasa de los jóvenes de `sexo = total` (121 valores, uno por país y año), `T6 percentiles` calcula los percentiles 25 y 75 y `T6 limites` calcula los límites con 1,5 veces la distancia entre ellos. `T6 limites al log` los escribe en el log. `T6 unir limites` los pega a todas las filas y `T6 marcar atipicos` escribe `atipico` en la nota de las tasas que se salgan. No se borra nada.

**8. Dejarlo en el formato común (últimas filas del lienzo).** `C11 formato largo` (*Row normaliser*) vuelve a poner un indicador por fila, y salen 3.267 filas. `T4 tramo de edad` apunta la edad real de cada grupo (`20-29`, `30-64` y `20-64`) y `C11 unidad` pone `miles` o `%`. `C11 orden de columnas` deja las columnas como las de los otros bloques, `C14 ordenar` ordena por país, año, sexo y grupo de edad, y `Guardar autoempleo` escribe el CSV.

## Las siete tareas del Apartado 4

| Tarea | Qué encontré | Pasos de Pentaho | Filas antes → después | Qué decidí y por qué |
|---|---|---|---|---|
| T1 errores | Los códigos de Grecia y de la UE no son ISO-2, y el sexo viene en letras | `T1 corregir paises`, `T1 sexo a palabras` | 7.622 → 7.622 | Uso los mismos códigos y palabras que el bloque 2, para que los bloques se puedan unir por país y sexo |
| T2 faltantes | `lfsa_egaps` tiene 111 valores vacíos, todos de autónomos y todos con bandera `u`, y 56 de ellos en el tramo `Y20-24`. Además le falta una fila entera, la de Croacia, 2015, mujeres, `Y20-24`, autónomas. `yth_empl_040` tiene 5 vacíos | `T2 vacios a nulo`, `T2 a numero`, `T2 banderas`, `T2 suma incompleta a nulo` | Al final quedan 20 `autonomos_miles` vacíos, y sus 20 tasas. Los 20 son de Luxemburgo. `ocupados_miles` no tiene ningún vacío | Si falta un sumando, la suma queda vacía y no se rellena con nada, ni con ceros ni con medias (criterios C6 y C7). Luxemburgo es el país más pequeño y Eurostat no publica sus cifras cuando son poco fiables |
| T3 redundancia (columnas) | `DATAFLOW`, `LAST UPDATE`, `freq`, `unit` y `CONF_STATUS` tienen el mismo valor en todas las filas, o van vacías. `isced11` solo vale `TOTAL` después del filtro | `T3 quitar columnas lfsa`, `T3 quitar columnas yth`, `T3 igualar campos yth` | 12 → 7 columnas | Una columna que siempre vale lo mismo no da información. La unidad, que es miles, la vuelvo a poner al final en `unidad` |
| T3 redundancia (fuentes) | Las dos fuentes dan los mismos autónomos jóvenes. De las 363 combinaciones de país, año y sexo, **305 coinciden**, **53 solo tienen valor en `yth_empl_040`**, 5 están vacías en las dos y **ninguna da un número distinto** | `T3 separar autonomos jovenes lfsa`, `T3 solo yth`, `T3 comparar yth y lfsa`, `T3 clasificar`, `T3 contar resultados`, `T3 resultado al log` | 2.541 → 2.178 grupos | Me quedo con `yth_empl_040`, porque tiene 5 vacíos y sumando los tramos de `lfsa_egaps` hay 58. Cuento como iguales dos valores que se diferencian en 0,1 o menos, porque Eurostat redondea cada tramo a un decimal y al sumar dos tramos puede variar el último decimal |
| T4 características | Las edades vienen en tramos de 5 años y el almacén usa joven, adulto y todos (criterio C4). La tasa no viene en ningún fichero | `T4 grupo de edad`, `T4 sumar tramos`, `T4 ordenar para pivotar`, `T4 autonomos y ocupados en columnas`, `T4 tasa de autoempleo`, `T4 fiabilidad de la tasa`, `T4 tramo de edad` | 7.622 → 2.541 → 1.089 | Joven es la suma de `Y20-24` e `Y25-29` (o `Y20-29` en `yth_empl_040`), adulto la de los siete tramos de 30 a 64, y todos es `Y20-64`, que es justo joven + adulto (ver T7 y la decisión del 13/11). El adulto lo saco sumando y no restando al total, porque restando quedaban 42 vacíos en las mujeres y sumando solo 9 |
| T5 enriquecer | En este bloque no añado datos de otra fuente. La tasa es un campo que calculo yo, y por eso va en T4 | Ninguno | 1.089 → 1.089 | El enriquecimiento del proyecto lo hace el bloque 4, con las coordenadas de Wikidata |
| T6 atípicos | Con la tasa de los jóvenes de `sexo = total`, el percentil 25 es 4,245, el 75 es 8,91 y los límites quedan en −2,75 y 15,91. El valor más alto es 14,36 (Eslovaquia, 2025), así que **no hay ningún atípico** | `T6 tasa joven total`, `T6 percentiles`, `T6 limites`, `T6 limites al log`, `T6 unir limites`, `T6 marcar atipicos` | 1.089 → 1.089, 0 marcadas | La profesora pidió comprobarlo aunque no los haya. Calculo los límites solo con `sexo = total`, porque si mezclo los tres sexos salen 17 tasas de hombres jóvenes de Grecia, Eslovaquia y Polonia, y no son errores. En esos países hay muchos más autónomos que en el resto |
| T7 validar | Todas las tasas están entre 0 y 100. Además, joven + adulto = todos en autónomos y ocupados | `T7 tasa entre 0 y 100`, `T7 fuera de rango`, `T7 grupos de edad en columnas`, `T7 comprobar suma de edades`, `T7 contar suma de edades`, `T7 suma de edades al log` | 1.089 → 1.089, 0 fuera de rango. Suma de edades en 363 celdas, **348 cuadran en las dos medidas, 15 sin dato de autónomos y 0 que no cuadren** | Los vacíos se permiten, porque ya se explican en T2. La suma es una comprobación de **consistencia interna**. Si un filtro o una suma fallasen, el total dejaría de cuadrar con sus partes. También cuenta como validación la comparación de T3, con 0 valores distintos entre las dos fuentes |

## Fiabilidad de los datos

Eurostat marca cada dato con una bandera. `u` significa poco fiable, `b` que la serie cambia de método ese año y `d` que la definición es distinta. Guardo las banderas en `nota` y, si hay una `u`, pongo `fiable = no` (criterio C8). Cuando sumo tramos, la nota junta las banderas de todos los sumandos, por ejemplo `bu`. La tasa no es fiable si no lo son sus autónomos o sus ocupados.

| Indicador | Fiables | No fiables |
|---|---|---|
| `autonomos_miles` | 988 | 101 |
| `ocupados_miles` | 1.086 | 3, todos de mujeres adultas de Luxemburgo de 2023 a 2025 |
| `tasa_autoempleo` | 988 | 101 |

No borro las filas poco fiables. Se quedan en el CSV con su marca, y en el análisis se decide si se usan.

## Gráficos de atípicos

Pentaho no dibuja gráficos de caja, así que los hago con `scripts/grafico_caja.py`, que sirve para los cuatro bloques y usa los mismos límites que el paso de atípicos de Pentaho.

| Gráfico | Qué se ve |
|---|---|
| `bloque-3_tasa_autoempleo_caja.png` | Una caja por país con la tasa de los jóvenes en los once años. Ningún punto cruza las líneas rojas de los límites. Alemania y Suecia tienen las tasas más bajas, y Polonia, Eslovaquia y Grecia las más altas |
| `bloque-3_tasa_autoempleo_lineas.png` | La tasa de cada país año a año. España baja de 8,1 % en 2015 a 5,6 % en 2025 y queda un poco por debajo de la UE-27, que se mantiene cerca del 6,5 %. Eslovaquia sube hasta el 14,4 % |

Desde el 13/11 el script calcula los percentiles con el mismo método que Pentaho (el percentil (n + 1) · p) y cada caja va del mínimo al máximo de su país, así que el gráfico dice exactamente lo mismo que la T6 (D42).

En el gráfico los límites salen −2,73 y 15,88, un poco distintos de los de Pentaho, porque Python calcula los percentiles de otra manera. Con los dos cálculos sale lo mismo, ningún atípico.

## Al juntarlo con los otros bloques (13/11)

El bloque 3 estaba terminado y validado por separado el 11/11 (capturas `p3_…`). El 13/11, al cruzar `autoempleo.csv` con `pobreza.csv` (bloque 2) y `gem_pais.csv` (bloque 4) por la clave del hecho (país, año, sexo y grupo de edad), salió un problema que no se veía mirando cada bloque solo.

**Antes.** El grupo `todos` no era la misma edad en todos los bloques.

| Bloque | Fichero | `todos` es | Por qué |
|---|---|---|---|
| 2 | `pobreza.csv` | 18-64 | `ilc_iw01` trae `Y18-64` |
| 3 | `autoempleo.csv` | **15-64** | `lfsa_egaps` no tiene 18-64, y usé `Y15-64` |
| 4 | `gem_pais.csv` | 18-64 | Es el tramo oficial del GEM |
| 2 | `perfil.csv` (dimensión) | 18-64 | Dice 18-64 para todas las medidas |

Eran 363 celdas del hecho (11 territorios × 11 años × 3 sexos) con dos edades distintas bajo el mismo nombre. Perfil es una dimensión común a todas las medidas, así que si `todos` cambia de significado según la medida, comparar la tasa de autoempleo con la TEA o con la pobreza de `todos` deja de valer.

**Qué decidimos y por qué.**

| Opción | Por qué no o por qué sí |
|---|---|
| Dejar 15-64 y explicarlo | `perfil.csv` seguiría diciendo algo falso |
| Hacer que la clave de Perfil sea el tramo de edad | `todos` se partiría en varias filas según la medida y el hecho dejaría de tener una fila por celda |
| **`todos` = `Y20-64` (elegida)** | `lfsa_egaps` lo trae sin ningún vacío, igual que `Y15-64`. Es exactamente joven (20-29) + adulto (30-64), así que se puede **comprobar** que las partes dan el total. Solo se diferencia de 18-64 en las personas de 18 y 19 años |

**Qué cambió en el `.ktr`.** Tres valores y una fila de pasos nueva.
- `Filtrar edades` y `T4 grupo de edad` usan `Y20-64` en vez de `Y15-64`, y `T4 tramo de edad` escribe `20-64`.
- Fila nueva abajo del lienzo, la T7 de la suma de edades (paso 6 bis).
- Cambian solo las 1.089 filas de `todos`. Joven, adulto, los vacíos (40), los no fiables (205) y la T6 quedan igual. España 2024, tasa de `todos` de 14,04 % a 14,14 %.

**Cómo se comprobó (después).** La T7 nueva da **348 celdas que cuadran en autónomos y ocupados, 15 sin dato de autónomos y 0 que no cuadren** (`p4_log_t7_suma.png`). El `.ktr` entero sigue dando TODO CUADRA, ahora con 50 pasos (`p4_lienzo.png` y `p4_step_metrics_…`). Además, en el bloque 2 se añadió a `perfil.csv` la columna `nota_edad`, que deja escrito que `todos` es 18-64 en el GEM e `ilc_iw01` y 20-64 aquí.

## Problemas que me encontré y cómo los resolví

| Problema | Por qué pasaba | Cómo lo resolví |
|---|---|---|
| Al comparar las dos fuentes, 37 parejas salían como distintas con una diferencia de justo 0,1 | El ordenador no guarda bien los decimales, y 57,0 − 56,9 le da 0,1000000000000014, que es más que 0,1 | Redondeo la diferencia a un decimal antes de compararla. Con eso quedan 305 que coinciden y ninguna distinta |
| La primera vez salían 812 combinaciones en vez de 1.089 | Si un paso tiene dos salidas, Pentaho reparte las filas entre ellas, una a cada lado, en vez de mandarlas todas a las dos | En `T2 suma incompleta a nulo`, botón derecho, *Data movement* y *Copy data to next steps*. En el lienzo la flecha lleva el icono de copiar |
| `validar_ktr.py` daba fallo en `T7 fuera de rango` | Un paso que no recibe ninguna fila no escribe en el log la línea que busca el script | He cambiado el script para que un paso que acaba bien con 0 filas cuente como correcto. También le pasaba al bloque 2 |
| En el lienzo los nombres de los pasos se pisaban y las flechas se cruzaban | Los pasos estaban donde iban cayendo | He colocado los pasos por filas, una por fase, sin cambiar nada de lo que hacen |

## Decisiones del bloque

Se pasan a `DECISIONES.md` cuando juntemos los bloques.

| Fecha | Decisión | Por qué | Quién |
|---|---|---|---|
| 07/11 | Un *Filter rows* por condición en vez de uno con tres condiciones | Así se ve cuántas filas quita cada filtro | Rares |
| 07/11 | El autor va en *Extended description* | *Created by* no se puede editar cuando se trabaja con `.ktr` sueltos, sin repositorio de Pentaho | Rares |
| 11/11 | Juntar las dos fuentes al principio, cada una con su `fuente`, y limpiarlas con los mismos pasos | Cada regla se escribe una sola vez y las dos fuentes se limpian igual | Rares |
| 11/11 | Los autónomos jóvenes salen de `yth_empl_040` y no de sumar tramos de `lfsa_egaps` | Dan los mismos números y `yth_empl_040` tiene 5 vacíos en vez de 58 | Rares |
| 11/11 | Si falta un tramo, la suma queda vacía | Una suma con huecos daría menos autónomos sin avisar | Rares |
| 11/11 | En la comparación, redondear la diferencia a un decimal antes de compararla con 0,1 | Si no, 37 parejas iguales salían como distintas | Rares |
| 11/11 | La tasa se redondea a dos decimales | Autónomos y ocupados vienen con un decimal, y más decimales en la tasa no aportan nada | Rares |
| 11/11 | Los límites de atípicos se calculan con la tasa de los jóvenes de `sexo = total` | Mezclando sexos salen como atípicas 17 tasas reales de hombres jóvenes | Rares |
| 11/11 | Hacer los gráficos con `scripts/grafico_caja.py`, común para los cuatro bloques | Pentaho no hace gráficos de caja y así los cuatro bloques los hacen igual. Hay que preguntar a la profesora si le vale (pregunta 4 de la guía) | Rares |
| 13/11 | `todos` pasa de `Y15-64` a `Y20-64` | Los otros bloques usan 18-64 y `lfsa_egaps` no lo tiene. `Y20-64` no tiene ningún vacío, como `Y15-64`, y es justo joven (20-29) + adulto (30-64), así que se puede validar en la T7. Solo se diferencia de 18-64 en las personas de 18 y 19 años (en España 2024, un 0,17 % menos de autónomos y un 0,91 % menos de ocupados que con `Y15-64`). Cambian las 1.089 filas de `todos`, y las de joven y adulto quedan igual, así que la T6 no cambia | Rares |
| 13/11 | Comprobar en la T7 que joven + adulto = todos, con tolerancia de 0,5 | Es una validación de consistencia que solo se puede hacer porque `todos` es `Y20-64`. La tolerancia sale del redondeo a un decimal de Eurostat | Rares |
| 11/11 | Ordenar el lienzo por filas, una por fase | La captura del lienzo va a la memoria y tiene que entenderse de un vistazo | Rares |

## Capturas

Las `p1_…` a `p3_…` son del bloque terminado por separado (11/11, 46 pasos). Las `p4_…` son de después de juntarlo con los otros bloques (13/11, 50 pasos), y prueban la solución de la sección «Al juntarlo con los otros bloques».

**`lfsa_egaps` tal cual viene, con países de fuera de la lista y valores vacíos con bandera `u`**

![`lfsa_egaps` tal cual viene, con países de fuera de la lista y valores vacíos con bandera `u`](bloque-3/p1_preview_lfsa_en_bruto.png)

**Las filas que leen las dos lecturas, que coinciden con las del fichero**

![Las filas que leen las dos lecturas, que coinciden con las del fichero](bloque-3/p1_lecturas_step_metrics.png)

**`lfsa_egaps` después de los filtros**

![`lfsa_egaps` después de los filtros](bloque-3/p2_preview_tras_filtros.png)

**Cuántas filas quita cada filtro**

![Cuántas filas quita cada filtro](bloque-3/p2_filtros_step_metrics.png)

**El `.ktr` entero en Spoon, con todos los pasos acabados sin error**

![El `.ktr` entero en Spoon, con todos los pasos acabados sin error](bloque-3/p3_lienzo.png)

**Las filas que lee y escribe cada uno de los 46 pasos, con 0 errores**

![Las filas que lee y escribe cada uno de los 46 pasos, con 0 errores](bloque-3/p3_step_metrics_1.png)

![Las filas que lee y escribe cada uno de los 46 pasos, con 0 errores (continuación)](bloque-3/p3_step_metrics_2.png)

**El recuento de la comparación de fuentes en el log (305 coinciden, 53 solo en `yth` y 5 vacías en las dos) y el final de la ejecución, con 3.267 filas guardadas**

![El recuento de la comparación de fuentes en el log (305 coinciden, 53 solo en `yth` y 5 vacías en las dos) y el final de la ejecución, con 3.267 filas guardadas](bloque-3/p3_log_t3.png)

**El `.ktr` después de integrar, con la fila nueva de la T7 (suma de edades) abajo y los 50 pasos acabados sin error**

![El `.ktr` después de integrar, con la fila nueva de la T7 (suma de edades) abajo y los 50 pasos acabados sin error](bloque-3/p4_lienzo.png)

**Las filas de los 50 pasos, con 0 errores. Los 4 pasos `T7 … suma de edades` reciben 363 filas**

![Las filas de los 50 pasos, con 0 errores. Los 4 pasos `T7 … suma de edades` reciben 363 filas](bloque-3/p4_step_metrics_1.png)

![Las filas de los 50 pasos, con 0 errores. Los 4 pasos `T7 … suma de edades` reciben 363 filas (continuación)](bloque-3/p4_step_metrics_2.png)

**El recuento de la T7 en el log, 348 celdas que cuadran en las dos medidas y 15 sin dato de autónomos**

![El recuento de la T7 en el log, 348 celdas que cuadran en las dos medidas y 15 sin dato de autónomos](bloque-3/p4_log_t7_suma.png)

## Cómo comprobarlo

Desde la raíz del repositorio, `python3 scripts/validar_ktr.py f1_limpiar_autoempleo.ktr` ejecuta el `.ktr` y da TODO CUADRA en los 50 pasos. En Spoon sale lo mismo. Además comprobé el resultado con un cálculo aparte en Python, y las 3.267 filas coinciden valor a valor con las de Pentaho.
