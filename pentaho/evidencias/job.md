# Job · `cargar_todo.kjb`, el trabajo que lanza todo el Apartado 4

**Quién lo hace.** Rares, el 19/11/2026 en la rama `job-a4` (limpiezas y unificación), y el 27/11/2026 en la rama `cerrar-a4` (vaciar el almacén y la carga).

## Qué hace

Es el punto 3 del Apartado 4 («un flujo de trabajo que gestione las distintas transformaciones y la carga de los datos resultantes en el almacén»). Un solo trabajo de Pentaho lanza en orden las cuatro limpiezas, la unificación y la carga en MySQL. Con un clic (o un comando) se rehace todo, desde los ficheros originales hasta el almacén lleno, y se puede relanzar las veces que haga falta sin duplicar nada.

![Lienzo del job del 19/11, antes de añadir la carga](job/job_01_lienzo_cargar_todo.png)

```mermaid
flowchart LR
  S((Start)) --> V[Rutas del proyecto<br>Set variables] --> A[f1 GEM país<br>y territorio] --> B[f1 GEM persona] --> C[f1 Pobreza] --> D[f1 Autoempleo] --> F[f2 Unificar] --> X[Vaciar almacén<br>SQL] --> G[f3 Cargar] --> OK((Success))
```

| Pieza | Qué hace | Por qué |
|---|---|---|
| **Start** | Arranca el trabajo | La flecha que sale de Start no lleva condición (candado), siempre sigue |
| **Rutas del proyecto** (*Set variables*) | Guarda `DIR_PENTAHO` = `${Internal.Entry.Current.Directory}`, la carpeta donde está el job, con ámbito *Valid in the Java Virtual Machine* y sustitución de variables activada | La ruta se escribe una sola vez, como enseñó la profesora en el Tema 7. Si se mueve el proyecto, no hay que tocar nada |
| **6 × Transformation** | Cada una lanza un `.ktr` como `${DIR_PENTAHO}/f1_….ktr` | Rutas relativas a la carpeta del job, así que funcionan en el ordenador de cualquiera del grupo |
| **Vaciar almacén** (*SQL*) | Con la conexión `mysql_almacen`, ejecuta `DELETE FROM` sobre `hecho_emprendimiento`, `dim_perfil`, `dim_tiempo` y `dim_territorio`, en ese orden y una sentencia cada vez (*Send SQL as single statement* sin marcar) | Sin esto, la segunda ejecución falla con clave duplicada en las dimensiones. Se borra primero el hecho (el hijo) y luego las dimensiones (los padres), el orden de las claves foráneas al revés, porque MySQL no deja borrar un país al que todavía apunta una fila del hecho. Solo se borran datos, la estructura no se toca. `staging` no hace falta, porque `f3` ya la vacía con *Truncate table* |
| **Parámetros del job** | `DB_HOST` = `localhost`, `DB_PORT` = `3306` y `DB_USER` = `apd`, los mismos que en `f3_cargar.ktr`. La contraseña sale de `DB_PASS` en `~/.kettle/kettle.properties` | La conexión del job necesita los mismos datos que la de `f3`, y la contraseña no llega al repositorio |
| **Flechas verdes** | *Follow when result is true* | Si una transformación falla, el trabajo se para ahí y no unifica datos a medias |
| **Success** | Cierra el trabajo con éxito | Es el fin que pide la profesora |

**Por qué este orden.** `f1_limpiar_gem_persona` lee `territorio.csv` para validar los países (T7), y ese fichero lo crea `f1_limpiar_gem_pais_territorio`, así que el bloque 4 va antes que el 1. Pobreza y autoempleo no dependen de nadie. `f2_unificar` lee los cuatro CSV limpios, y `f3_cargar` lee `emprendimiento.csv` y los CSV limpios, así que van los últimos.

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

Filas que escribe `f3_cargar` en la segunda ejecución (del log), y filas que hay en MySQL después (`SELECT COUNT(*)`):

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
