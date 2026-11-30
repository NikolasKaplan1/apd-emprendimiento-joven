# Bloque 4 · GEM por país y Territorio

**Quién lo hace.** Alejandro (Alex)

Salidas: `datos/limpios/gem_pais.csv` (108 filas) y `datos/limpios/territorio.csv` (11 filas). Transformación: `pentaho/f1_limpiar_gem_pais_territorio.ktr`.

## Tareas

Una fila por tarea. Si una no aplica a estos datos, se apunta igual con la comprobación que lo demuestra.

| Tarea | Qué se encontró | Paso de Pentaho | Filas antes → después | Decisión y por qué |
|---|---|---|---|---|
| T1 errores | El GEM nombra los países en inglés (`Spain`, `Greece`) y Wikidata llama «Reino de los Países Bajos» a los Países Bajos, así que los nombres no cruzan. Eurostat usa `EL` para Grecia. `year` venía como texto. Además, Wikidata da para Países Bajos la entidad `Q29999` (el Reino, con las islas del Caribe), pero los datos de Eurostat son de los Países Bajos europeos, que son `Q55`. | `T1 tabla referencia` (Data grid), `T1 pais desde nombre_gem` y `T1 codigos desde iso2` (Stream lookup), `T1 renombrar columnas`, `T1 tipos numericos`, `T1 Paises Bajos id` y `T1 Paises Bajos nombre` (Value mapper) | GEM: 1.227 → 1.227 tras el lookup (`pais` nulo fuera de los 10) | Tabla de referencia de 11 territorios (`pais`, `codigo_eurostat`, `nombre_gem`, `nombre_es`, `es_agregado`). Grecia: `pais` = `GR` y `codigo_eurostat` = `EL`. El nombre en español sale de la tabla, no de Wikidata. `year` → `anio` entero. `Q29999` pasa a `Q55` y «Kingdom of the Netherlands» a «Netherlands» (comprobado en Wikidata el 13/11/2026), para que el país del almacén sea el mismo que miden Eurostat y el GEM |
| T2 faltantes | Tras filtrar quedan 108 filas, no 110: no existe fila de Países Bajos 2024 ni de Grecia 2025. No hay ninguna TEA vacía en las 1.227 filas. EU27 no tiene `nombre_gem` (el GEM no publica la UE). | `T2 solo 10 paises 2015-2025` (Filter rows), `T2 solo mis 10 paises` (Wikidata) | GEM: 1.227 → 108. Wikidata: 60 → 10 | No se inventan los dos huecos: esas combinaciones no tienen fila. `nombre_gem` de EU27 y `nota` quedan nulos, nunca 0 ni cadena vacía. |
| T3 redundancia | El GEM trae 18 columnas y solo hacen falta 3. En Wikidata hay países repetidos (BA ×3, LV ×2, VA ×9), pero ninguno es de los 10; se comprueba igualmente. | `T3 columnas necesarias` (Select values), `T3 quitar repetidos` (Unique rows HashSet por `iso2`), `T3 orden de columnas`, `T3 columnas territorio` | GEM: 18 → 3 columnas (1.227 filas). Wikidata: 10 → 10 | Se queda solo `economy`, `year` y la TEA (→ `valor`). En territorio se compara solo `iso2`, una fila por país. |
| T4 características | `sexo`, `tramo_edad`, `grupo_edad`, `indicador`, `unidad`, `fuente`, `fiable` y `nota` no vienen en el fichero y se crean fijos. | `T4 columnas fijas` (Add constants) | 108 → 108 (3 → 11 columnas) | `sexo` = total, `tramo_edad` = 18-64, `grupo_edad` = todos, `indicador` = tea_publicada, `unidad` = %, `fuente` = gem_indicadores, `fiable` = si, `nota` nulo. El GEM publica la TEA de todo el 18-64, sin separar por sexo ni edad. |
| T5 enriquecer | Wikidata aporta las coordenadas (`Point(longitud latitud)`, con la longitud primero). También aporta el nombre en inglés, la capital y el identificador de cada país (`http://www.wikidata.org/entity/Q183`), que hace falta para las tripletas del A5. | `T5 sacar longitud y latitud` (Replace in string con regex), `T1 tipos numericos territorio`, `T5 fila EU27`, `T5 añadir fila EU27` (la misma expresión regular saca `id_wikidata` de la URL con `^http://www\.wikidata\.org/entity/(Q[0-9]+)$`) | Wikidata: 60 → 10 países → 11 con EU27 | Se añade `?coord` al script de descarga. `latitud` y `longitud` como número con 6 decimales. EU27 va sin coordenadas porque es un agregado, no un punto del mapa. `territorio.csv` sale con `nombre_en`, `id_wikidata` y `capital`. La fila EU27 lleva `European Union` y `Q458` y no lleva capital, porque la UE no tiene una oficial |
| T6 atípicos | Con los 108 valores de la TEA: P25 = 6,25 y P75 = 10,20 (Pentaho), RIC = 3,95, límites 0,325 y 16,125. El mínimo es 1,6 y el máximo 14,2, así que **no hay ningún atípico** (`W=0`). El script `grafico_caja.py` calcula los percentiles con otro método (inclusivo) y da límites 0,575 y 15,975, también sin atípicos. | `T6 percentiles de valor` (Univariate statistics), `T6 limite de caja` (Calculator), `T6 unir limites a cada fila` (Join rows) y `T6 atipicos` (Filter rows) | 108 → 108 (0 atípicos) | Se mira aunque no haya atípicos. No se marca nada en `nota` ni se borra ninguna fila. Gráficos con `scripts/grafico_caja.py`: `bloque-4_tea_publicada_caja.png` y `bloque-4_tea_publicada_lineas.png`. |
| T7 validar | Comprobado al ejecutar el `.ktr` (11/11/2026): los 10 países encuentran su código (10 de 10), las 10 latitudes están entre −90 y 90 (`T7 latitud entre -90 y 90` lee 10 y escribe 10, sin errores) y España total/todos da 6,20 (2019), 5,20 (2020), 5,50 (2021) y 6,00 (2022) en `gem_pais.csv`. El 13/11 se cotejó con la `tea_calculada` del bloque 1 en `f2_unificar` (ver `f2.md`, apartado 4). | `T7 latitud entre -90 y 90` + `T7 abortar si latitud fuera de rango` | 10 → 10 países; 108 y 11 filas escritas | Si una latitud saliera fuera de rango, la transformación se aborta con un mensaje (señal de longitud y latitud cambiadas). |

## Decisiones del bloque

Se pasan a `DECISIONES.md` al juntar los bloques.

| Fecha | Decisión | Por qué | Quién |
|---|---|---|---|
| 11/11/2026 | `es_agregado` con valores `si`/`no` | Coherente con `fiable`; la guía no fija los valores | Alex |
| 11/11/2026 | `fuente` = `gem_indicadores`, `fiable` = `si`, `unidad` = `%` en `gem_pais.csv` | La guía da el ejemplo de Eurostat pero no el del GEM | Alex |
| 11/11/2026 | El nombre en español sale de la tabla de referencia | Wikidata llama «Reino de los Países Bajos» a los Países Bajos | Alex |
| 11/11/2026 | No se rellenan Países Bajos 2024 ni Grecia 2025 | No existen en el GEM; no se inventan | Alex |
| 11/11/2026 | EU27 en `territorio.csv` sin coordenadas | Es un agregado, no un lugar | Alex |
| 11/11/2026 | CSV con separador `,`, saltos LF y UTF-8, decimal con punto | Igual en los cuatro bloques | Alex |
| 12/11/2026 | Límites de atípicos con el percentil de Pentaho (6,25 y 10,20); el script usa el método inclusivo y da 0,575 y 15,975 | Dos métodos de cálculo; con ambos hay 0 atípicos | Alex |
| 13/11/2026 | `territorio.csv` lleva `nombre_en`, `id_wikidata` y `capital`, sacados de Wikidata en el mismo `.ktr` | Lo pide el diseño (dimensión Territorio) y el A5 necesita el identificador | Grupo (hecho por Rares en la clase del 13/11) |
| 13/11/2026 | Países Bajos es `Q55` y no `Q29999` | La tabla de referencia sabe que la fuente se equivoca para nuestro caso, y se corrige con un paso visible y no a mano en el CSV | Grupo (hecho por Rares en la clase del 13/11) |

## Capturas

Las hizo Alejandro el 30/11 con el `.ktr` que está en `main`, ejecutado entero en Spoon.

**El `.ktr` entero en Spoon, con todos los pasos acabados sin error.** Arriba va la rama del GEM (T1 a T4 y la T6 a la derecha) y abajo la de Wikidata (T5 y T7), que acaba en `territorio.csv`.

![El `.ktr` entero en Spoon, con todos los pasos acabados sin error](bloque-4/b4_01_lienzo.png)

**Las filas de cada paso, con 0 errores.** El GEM entra con 1.227 filas y `T2 solo 10 paises 2015-2025` deja 108. Wikidata entra con 60 y `T2 solo mis 10 paises` deja 10. `T5 añadir fila EU27` suma la fila 11. `T6 atipicos` escribe 0 filas, porque no hay ningún atípico. `T7 abortar si latitud fuera de rango` no recibe ninguna fila.

![Las filas de cada paso, con 0 errores](bloque-4/b4_02_step_metrics.png)

**El fichero del GEM tal cual viene.** Trae los países en inglés (`Spain`, `Netherlands`), países de fuera de Europa y 18 columnas, de las que solo usamos `economy`, `year` y la TEA. Es lo que arreglan la T1 y la T3.

![El fichero del GEM tal cual viene](bloque-4/b4_03_preview_gem_indicadores.png)

**El fichero de Wikidata tal cual viene.** Se ven los países repetidos (Bosnia y Herzegovina y Letonia salen dos veces), las coordenadas como `Point(longitud latitud)` y los Países Bajos como `Q29999`, «Reino de los Países Bajos». Por eso existen `T3 quitar repetidos`, `T5 sacar longitud y latitud` y los dos pasos `T1 Paises Bajos`.

![El fichero de Wikidata tal cual viene](bloque-4/b4_04_preview_paises_europa.png)

**Los 10 países después de sacar la longitud y la latitud.** Cada `Point(…)` ya está partido en dos números y el código de Eurostat de Grecia es `EL`. Países Bajos sigue siendo `Q29999`, porque aún no ha pasado por la corrección.

![Los 10 países después de sacar la longitud y la latitud](bloque-4/b4_05_preview_latitud_longitud.png)

**Los límites de la T6.** Con los 108 valores, P25 = 6,25 y P75 = 10,2, el RIC es 3,95 y los límites son 0,325 y 16,125. El mínimo (1,6) y el máximo (14,2) quedan dentro, así que no hay atípicos.

![Los límites de la T6](bloque-4/b4_06_preview_t6_limites.png)

**`territorio.csv` antes de guardarse.** Salen las 11 filas. Países Bajos ya es `Q55` y «Netherlands». La fila de la UE-27 va sin coordenadas ni capital y con `es_agregado` = `si`.

![`territorio.csv` antes de guardarse](bloque-4/b4_07_preview_territorio.png)
