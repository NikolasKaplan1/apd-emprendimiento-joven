# Job · `cargar_todo.kjb`, el trabajo que lanza todo el Apartado 4

**Quién lo hace.** Rares, el 19/11/2026 en la rama `job-a4` (limpiezas y unificación), y el 27/11/2026 en la rama `cerrar-a4` (vaciar el almacén, la carga, el paso por `staging` y la consulta a Wikidata).

## Qué hace

Es el punto 3 del Apartado 4 («un flujo de trabajo que gestione las distintas transformaciones y la carga de los datos resultantes en el almacén»). Un solo trabajo de Pentaho lanza en orden las cuatro limpiezas, la unificación y la carga en MySQL. Con un clic (o un comando) se rehace todo, desde los ficheros originales hasta el almacén lleno, y se puede relanzar las veces que haga falta sin duplicar nada.

![Lienzo del job a 27/11, con la consulta a Wikidata y la carga por staging](job/job_03_lienzo_con_wikidata_y_staging.png)

La flecha roja de «Consultar Wikidata» solo se sigue si la consulta falla. El candado de «Sin Wikidata» es una flecha sin condición, porque después del aviso el job sigue igual.

```mermaid
flowchart LR
  S((Start)) --> V[Rutas del proyecto<br>Set variables] --> C[Carpeta intermedios] --> W[Consultar Wikidata<br>HTTP] -->|bien| G0[Guardar consulta<br>Copy files] --> A[f1 GEM país<br>y territorio]
  W -->|falla| L[Sin Wikidata<br>Write to log] --> A
  A --> B[f1 GEM persona] --> C[f1 Pobreza] --> D[f1 Autoempleo] --> F[f2 Unificar] --> G[f3 Cargar staging] --> X[Vaciar almacén<br>SQL] --> H[f4 Cargar almacén] --> OK((Success))
```

| Pieza | Qué hace | Por qué |
|---|---|---|
| **Start** | Arranca el trabajo | La flecha que sale de Start no lleva condición (candado), siempre sigue |
| **Rutas del proyecto** (*Set variables*) | Guarda `DIR_PENTAHO` = `${Internal.Entry.Current.Directory}`, la carpeta donde está el job, con ámbito *Valid in the Java Virtual Machine* y sustitución de variables activada | La ruta se escribe una sola vez, como enseñó la profesora en el Tema 7. Si se mueve el proyecto, no hay que tocar nada |
| **Carpeta intermedios** (*Create a folder*) | Crea `datos/intermedios/` si no existe | Esa carpeta no se sube a GitHub, y sin ella la entrada *HTTP* falla al escribir (lo vimos al probarlo) |
| **Consultar Wikidata** (*HTTP*) | Manda la consulta SPARQL de `scripts/descargar_wikidata_paises.sh` a `https://query.wikidata.org/sparql`, con las cabeceras `Accept: text/csv` y un `User-Agent` propio, y guarda la respuesta en `datos/intermedios/wikidata_paises_europa.csv` | Es la conexión con un **servicio web** que pide el enunciado. Wikidata rechaza los clientes sin `User-Agent` |
| **Guardar consulta** (*Copy files*) | Si la consulta va bien, copia la respuesta a `datos/originales/wikidata/paises_europa.csv`, que es lo que lee `f1_limpiar_gem_pais_territorio` | Si falla, la entrada *HTTP* deja un fichero vacío. Por eso no escribe directamente en `originales`, y una caída de Wikidata no nos borra la copia buena |
| **Sin Wikidata** (*Write to log*) | Si la consulta falla (flecha roja), deja un aviso en el log y el job sigue con la copia guardada | Sin red el trabajo se puede reproducir igual. Como la copia está en git, si Wikidata cambia algún dato lo vemos en `git diff` |
| **7 × Transformation** | Cada una lanza un `.ktr` como `${DIR_PENTAHO}/f1_….ktr` | Rutas relativas a la carpeta del job, así que funcionan en el ordenador de cualquiera del grupo |
| **Vaciar almacén** (*SQL*) | Con la conexión `mysql_almacen`, ejecuta `DELETE FROM` sobre `hecho_emprendimiento`, `dim_perfil`, `dim_tiempo` y `dim_territorio`, en ese orden y una sentencia cada vez (*Send SQL as single statement* sin marcar) | Sin esto, la segunda ejecución falla con clave duplicada en las dimensiones. Se borra primero el hecho (el hijo) y luego las dimensiones (los padres), el orden de las claves foráneas al revés, porque MySQL no deja borrar un país al que todavía apunta una fila del hecho. Solo se borran datos, la estructura no se toca. `staging` no hace falta, porque `f3` ya la vacía con *Truncate table*. Va después de `f3` y no antes, para que si falla la copia en `staging` el almacén se quede con la última carga buena |
| **Parámetros del job** | `DB_HOST` = `localhost`, `DB_PORT` = `3306` y `DB_USER` = `apd`, los mismos que en `f3_cargar_staging.ktr` y `f4_cargar_almacen.ktr`. La contraseña sale de `DB_PASS` en `~/.kettle/kettle.properties` | La conexión del job necesita los mismos datos que las de la carga, y la contraseña no llega al repositorio |
| **Flechas verdes** | *Follow when result is true* | Si una transformación falla, el trabajo se para ahí y no unifica datos a medias |
| **Success** | Cierra el trabajo con éxito | Es el fin que pide la profesora |

**Por qué este orden.** `f1_limpiar_gem_persona` lee `territorio.csv` para validar los países (T7), y ese fichero lo crea `f1_limpiar_gem_pais_territorio`, así que el bloque 4 va antes que el 1. Pobreza y autoempleo no dependen de nadie. `f2_unificar` lee los cuatro CSV limpios. `f3_cargar_staging` lee `emprendimiento.csv` y los CSV limpios, y `f4_cargar_almacen` lee lo que `f3` deja en `staging`, así que van los últimos y en ese orden.

## Resultado

![Job metrics](job/job_02_job_metrics_todo_success.png)

| Comprobación | Resultado |
|---|---|
| Las 7 entradas en *Job metrics* | Todas *Success* |
| Tiempo en Spoon | 16 segundos (14:24:54 a 14:25:10) |
| Desde la terminal, sin Spoon | `kitchen.sh -file=pentaho/cargar_todo.kjb` termina con código 0 en 15 segundos |
| Los 8 CSV de `datos/limpios/` y `datos/unificado/` | **Idénticos** a los de `main` (`git status` no enseña ningún cambio). El job reproduce exactamente lo validado |
| Rutas de un ordenador concreto dentro del `.kjb` | Ninguna |

Filas que escribe cada transformación al ejecutarse desde el job (del *Logging*), las mismas que en las evidencias de cada bloque:

| Transformación | Salida | Filas |
|---|---|---|
| `f1_limpiar_gem_pais_territorio` | `gem_pais.csv` y `territorio.csv` | 108 y 11 |
| `f1_limpiar_gem_persona` | `gem_persona.csv` | 1.350 |
| `f1_limpiar_pobreza` | `pobreza.csv`, `tiempo.csv` y `perfil.csv` | 1.452, 11 y 9 |
| `f1_limpiar_autoempleo` | `autoempleo.csv` | 3.267 |
| `f2_unificar` | `emprendimiento.csv` | 1.089 |

## Relanzar sin duplicar (27/11)

El job se lanzó **dos veces seguidas** desde la terminal, con `kitchen.sh -file=pentaho/cargar_todo.kjb`. Las dos terminan con **código 0**, en 17 y 18 segundos, y sin ninguna línea de error en el log.

Filas que escribe `f3_cargar` en la segunda ejecución (del log), y filas que hay en MySQL después (`SELECT COUNT(*)`).

| Base | Tabla | Escritas | En MySQL | Esperadas |
|---|---|---|---|---|
| staging | `stg_autoempleo` | 3.267 | 3.267 | 3.267 |
| staging | `stg_gem_pais` | 108 | 108 | 108 |
| staging | `stg_gem_persona` | 1.350 | 1.350 | 1.350 |
| staging | `stg_pobreza` | 1.452 | 1.452 | 1.452 |
| almacen | `dim_territorio` | 11 | 11 | 11 |
| almacen | `dim_tiempo` | 11 | 11 | 11 |
| almacen | `dim_perfil` | 9 | 9 | 9 |
| almacen | `hecho_emprendimiento` | 1.089 | 1.089 | 1.089 |

Las celdas con dato tampoco cambian (`tea_calculada` 675 y `tea_publicada` 108, las del diccionario de medidas), y los CSV de `datos/` siguen idénticos a los de `main`. **Con esto el punto 3 del Apartado 4 está completo.**

**Cómo se probó que no duplica.** Si el vaciado fallara, la segunda ejecución pararía con clave duplicada en las dimensiones y el hecho. Si no hubiera claves, las tablas tendrían el doble de filas. No pasa ninguna de las dos cosas.

## Con la carga partida en dos (27/11)

Después de partir la carga en `f3_cargar_staging` y `f4_cargar_almacen` ([`f3.md`](f3.md), paso 9), volvimos a lanzar el job **dos veces seguidas** con `kitchen.sh`. Las dos terminan con **código 0**, en 18 segundos, y sin errores.

| Transformación | Lee de | Escribe en | Filas |
|---|---|---|---|
| `f3_cargar_staging` | 8 CSV de `datos/limpios/` y `datos/unificado/` | 8 tablas de `staging` | 3.267, 108, 1.350, 1.452, 11, 11, 9 y 1.089 |
| `f4_cargar_almacen` | 4 tablas de `staging` (*Table input*) | 3 dimensiones y el hecho de `almacen` | 11, 11, 9 y 1.089 |

El hecho que queda en MySQL es **idéntico** a `emprendimiento.csv` (0 celdas distintas en 1.089 filas).

También lo lanzamos desde Spoon. Las 15 entradas terminan en *Success*, en 26 segundos (12:47:40 a 12:48:06), y «Consultar Wikidata» sigue la flecha de éxito.

![Job metrics del 27/11, todo Success](job/job_04_job_metrics_todo_success.png)

Las capturas `job_01` y `job_02` son las del 19/11, antes de añadir la carga, y se quedan como evidencia de esa versión.

## Wikidata como servicio web (27/11)

Hasta ahora la tabla de países de Wikidata se bajaba con un script de bash, fuera de Pentaho. El enunciado pide que Pentaho se conecte con BD, ficheros y servicios web, y solo leíamos ficheros. Ahora la consulta la hace el job.

**Por qué en el job y no dentro de `f1_limpiar_gem_pais_territorio`.** Así no tocamos una transformación ya validada, que es de Alejandro, y la consulta se hace una vez al principio, antes de que nadie lea el fichero.

**Problemas que encontramos al probarlo.**

| Problema | Cómo lo vimos | Arreglo |
|---|---|---|
| Si la consulta falla, la entrada *HTTP* crea el fichero de destino **vacío** (0 bytes) | Probamos con una consulta mal escrita a propósito. Wikidata devolvió el error 400 y el fichero quedó vacío | Se descarga a `datos/intermedios/` y solo se copia a `originales` si ha ido bien |
| La entrada *HTTP* no crea la carpeta de destino | Al probar con una carpeta que no existía, `Error creating output file! Parent directory … does not exist` | Entrada *Create a folder* antes de la consulta |

**Prueba.**
- La respuesta que baja Pentaho es **idéntica, byte a byte**, a la que baja el script (60 países, 7.546 bytes).
- Con una consulta mal escrita, el job sigue por la flecha roja, escribe el aviso y la copia guardada no cambia.
- **Si falla, el log enseña líneas `ERROR`** de «Consultar Wikidata» (por ejemplo `StatusCode: 400`), aunque el job acaba bien. Es lo esperado. Pentaho apunta el fallo de esa entrada, el job sigue por la flecha roja y al final dice *Success*. Lo que importa es la línea del aviso, «No se pudo consultar Wikidata. Sigo con la copia guardada…».
- El job entero, con la consulta, termina con **código 0 en 23 segundos**. Ningún CSV de `datos/` cambia (`git status` limpio), así que la limpieza, el almacén y las cifras siguen siendo las mismas.

**Si Wikidata cambia algo.** Cada ejecución vuelve a escribir `datos/originales/wikidata/paises_europa.csv`, que está en GitHub, con lo que devuelve Wikidata ese día. Hasta ahora sale idéntico. Pero si alguien edita en Wikidata una capital o unas coordenadas, el fichero saldrá modificado en `git status` y puede cambiar `territorio.csv`. La regla es no subir ese cambio sin mirarlo. Se revisa con `git diff`, se decide en grupo si nos lo quedamos y, si no, se deja como estaba con `git checkout -- datos/`. Así el dato cambia solo cuando lo decidimos, y queda en el historial cuándo y por qué.
