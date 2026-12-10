# Transformaciones de Pentaho

Todas usan rutas relativas (`${Internal.Entry.Current.Directory}`), así que abren igual en cualquier ordenador si se mantiene la estructura del repositorio.

## Exploración (`exploracion/`)

Un `.ktr` por fuente, con un paso de lectura por fichero, para abrir cualquier dato en Spoon y hacer *Preview*. **No limpian nada**, porque es la fase de exploración. Todo se lee como texto (salvo la Seguridad Social) para ver los datos tal cual. Los tipos se fijan al limpiar.

| `.ktr` | Pasos | Filas |
|---|---|---|
| `f0_explorar_eurostat` | 18 | 3.533.755 |
| `f0_explorar_ine` | 13 | 612.509 |
| `f0_explorar_ocde` | 1 | 347.320 |
| `f0_explorar_gem_persona` | 5 (4 años y el diccionario) | 289.784 |
| `f0_explorar_gem_2022` | 1 | 84.217 |
| `f0_explorar_ss_regimen` | 1 | 3.560 |
| `f0_explorar_ss_edad` | 1 | 3.560 |
| `f0_explorar_banco_mundial` | 8 (7 indicadores y los metadatos) | 2.127 |
| `f0_explorar_gem_nes` | 2 (datos y diccionario) | 1.239 |
| `f0_explorar_gem_indicadores` | 1 | 1.227 |
| `f0_explorar_gem_pais` | 4 | 189 |
| `f0_explorar_ministerio_aut9` | 2 (lectura y quitar columnas vacías) | 107 |
| `f0_explorar_wikidata` | 1 | 60 |

## Limpieza (F1)

Un `.ktr` por bloque, que lee sus fuentes, las limpia de una tirada y escribe un CSV en `datos/limpios/` con el formato largo común. Lo que hace cada paso, las filas antes y después y las decisiones están en [`evidencias/`](EVIDENCIAS.md).

| `.ktr` | Qué hace | Salida |
|---|---|---|
| `f1_limpiar_gem_persona` | Bloque 1. TEA calculada y encuestados de 2015 a 2022, de los ocho CSV del GEM por persona (`gem_aps_persona_mundo/`). Lee cada año en su propia rama, filtra los 10 países y las edades de 18 a 64, calcula la TEA ponderada con cuatro agrupaciones, marca los atípicos y valida con un *Data validator* contra `territorio.csv`. El parámetro `DATA_DIR` apunta a la carpeta de los CSV | `gem_persona.csv` (1.350 filas) |
| `f1_limpiar_pobreza` | Bloque 2. Riesgo de pobreza de asalariados y autónomos de 2015 a 2025, de `ilc_iw01`, con los grupos joven (20-29) y todos (18-64). Crea también las dimensiones Tiempo y Perfil con *Data grid* | `pobreza.csv` (1.452 filas), `tiempo.csv` (11) y `perfil.csv` (9) |
| `f1_limpiar_autoempleo` | Bloque 3. Autónomos, ocupados y tasa de autoempleo de 2015 a 2025, de `lfsa_egaps` y `yth_empl_040`. Suma los tramos de edad, compara las dos fuentes (tarea de redundancia) y marca los atípicos | `autoempleo.csv` (3.267 filas) |
| `f1_limpiar_gem_pais_territorio` | Bloque 4. TEA publicada por el GEM de 2015 a 2025 y dimensión Territorio, enriquecida con Wikidata (coordenadas, nombre en inglés, capital e identificador) | `gem_pais.csv` (108 filas) y `territorio.csv` (11) |

## Unificación (F2)

| `.ktr` | Qué hace | Salida |
|---|---|---|
| `f2_unificar` | Lee los cuatro CSV limpios, los une, ordena por celda (`pais`, `anio`, `sexo`, `grupo_edad`) y pasa los indicadores a columnas con *Row denormaliser*, con una columna `_fiable` para cada medida de Eurostat. Quita las columnas que solo tienen sentido por valor (`tramo_edad`, `unidad`, `fuente`, `nota`), que se guardan en `staging`. La T7 cuenta las celdas con dato de cada medida y compara la TEA calculada con la publicada (67 de 75 a menos de una décima) | `datos/unificado/emprendimiento.csv` (1.089 filas, 16 columnas) |

## Trabajo (`.kjb`)

| `.kjb` | Qué hace |
|---|---|
| `cargar_todo` | Consulta Wikidata con una entrada *HTTP* (SPARQL) y guarda la respuesta como fuente original. Si no hay red, sigue con la copia guardada. Después lanza en orden `f1_limpiar_gem_pais_territorio`, `f1_limpiar_gem_persona`, `f1_limpiar_pobreza`, `f1_limpiar_autoempleo` y `f2_unificar`, copia todo en `staging` con `f3_cargar_staging`, vacía el almacén con una entrada SQL (el hecho y luego las dimensiones) y lo carga desde `staging` con `f4_cargar_almacen`. Un *Set variables* guarda la carpeta del job en `DIR_PENTAHO` y cada transformación se llama con `${DIR_PENTAHO}/…ktr`. Se ejecuta en Spoon o, desde la raíz del repositorio, con `kitchen.sh -file="$PWD/pentaho/cargar_todo.kjb"`. Detalle en [`evidencias/job.md`](evidencias/job.md) |

## Carga en MySQL (F3 y F4)

| `.ktr` | Qué hace | Salida |
|---|---|---|
| `f3_cargar_staging` | Lee los 8 CSV (los cuatro limpios en largo, las tres dimensiones y `emprendimiento.csv`) y los copia tal cual en `staging`, vaciando antes cada tabla. Hasta el 27/11 se llamaba `f3_cargar` y también cargaba el almacén | `staging` (8 tablas) |
| `f4_cargar_almacen` | Lee `staging` con cuatro *Table input* y carga las tres dimensiones en `almacen` y, cuando terminan, el hecho (*Block this step until steps finish*). Va aparte de `f3` porque dentro de una transformación los pasos arrancan a la vez y podría leer `staging` antes de que esté escrita. Conexiones y nombres de tabla con variables, y la contraseña en `kettle.properties` de cada ordenador. Cómo prepararlo en [`evidencias/f3.md`](evidencias/f3.md) | `almacen` (3 dimensiones y el hecho, 1.089 filas) |

## Comprobación

`python3 scripts/validar_ktr.py`, desde la raíz del repositorio, ejecuta cada `.ktr` con `pan.sh` y compara, paso a paso, las filas que lee Pentaho con las que tiene el fichero. Para el job se le pasan los cinco `.ktr` que limpian y unifican, como en el paso 5 de «Reproducir el trabajo» del [README](../README.md). Sin argumentos valida también los de `exploracion/`, y los que leen ficheros grandes necesitan descargarlos antes (ver [`fichas/README.md`](../fichas/README.md)). Si Pentaho no está en `~/Aplicaciones/Pentaho`, la ruta de `pan.sh` se da con `PENTAHO_PAN`. Un paso que no recibe ninguna fila, como la salida de errores de un *Data validator* sin errores, cuenta como correcto.

Los dos gráficos de atípicos de cada bloque (tarea T6) se dibujan con `scripts/grafico_caja.py`, porque Pentaho no hace gráficos de caja. Por ejemplo, `python3 scripts/grafico_caja.py datos/limpios/autoempleo.csv tasa_autoempleo --bloque 3`. Calcula los percentiles con el mismo método que *Univariate statistics* de Pentaho, así que sus límites de 1,5 × RIC son los de la T6 de cada bloque, y guarda las imágenes en `evidencias/`.

Los dos gráficos de los pesos del bloque 1 (`bloque-1_peso_caja.png` y `bloque-1_peso_lineas.png`) se dibujan con `python3 scripts/grafico_pesos.py`. Lee los ocho CSV del GEM de `datos/originales/gem_aps_persona_mundo/`, aplica los mismos filtros que la T1 y la T2 de `f1_limpiar_gem_persona.ktr` (deben quedar 401.511 personas) y marca como atípicos los pesos que se salen de 1,5 × RIC dentro de su país.

`python3 scripts/explicar_tea.py` explica las 8 TEA que no cuadran en la T7 de `f2_unificar` (ver [`evidencias/f2.md`](evidencias/f2.md), apartado 4).

`python3 scripts/atipicos_varias_variables.py` busca atípicos en varias variables a la vez con los tres algoritmos del Tema 6 (Isolation Forest, LOF y DBSCAN), porque Pentaho no los tiene. Usa una fila por país y año de los jóvenes y guarda los gráficos, las tablas y la sensibilidad a los parámetros en `evidencias/atipicos/` (ver [`evidencias/atipicos.md`](evidencias/atipicos.md)).
