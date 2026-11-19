# Job · `cargar_todo.kjb`, el trabajo que lanza todo el Apartado 4

**Quién lo hace.** Rares, el 19/11/2026, en la rama `job-a4`.

## Qué hace

Es el punto 3 del Apartado 4. Un solo trabajo de Pentaho lanza, en orden, las cuatro limpiezas y la unificación. Con un clic (o un comando) se rehace todo, desde los ficheros originales hasta `datos/unificado/emprendimiento.csv`.

![Lienzo del job](job/job_01_lienzo_cargar_todo.png)

```mermaid
flowchart LR
  S((Start)) --> V[Rutas del proyecto<br>Set variables] --> A[f1 GEM país<br>y territorio] --> B[f1 GEM persona] --> C[f1 Pobreza] --> D[f1 Autoempleo] --> F[f2 Unificar] --> OK((Success))
```

| Pieza | Qué hace | Por qué |
|---|---|---|
| **Start** | Arranca el trabajo | La flecha que sale de Start no lleva condición (candado), siempre sigue |
| **Rutas del proyecto** (*Set variables*) | Guarda `DIR_PENTAHO` = `${Internal.Entry.Current.Directory}`, la carpeta donde está el job, con ámbito *Valid in the Java Virtual Machine* y sustitución de variables activada | La ruta se escribe una sola vez, como enseñó la profesora en el Tema 7. Si se mueve el proyecto, no hay que tocar nada |
| **5 × Transformation** | Cada una lanza un `.ktr` como `${DIR_PENTAHO}/f1_….ktr` | Rutas relativas a la carpeta del job, así que funcionan en el ordenador de cualquiera del grupo |
| **Flechas verdes** | *Follow when result is true* | Si una transformación falla, el trabajo se para ahí y no unifica datos a medias |
| **Success** | Cierra el trabajo con éxito | Es el fin que pide la profesora |

**Por qué este orden.** `f1_limpiar_gem_persona` lee `territorio.csv` para validar los países (T7), y ese fichero lo crea `f1_limpiar_gem_pais_territorio`, así que el bloque 4 va antes que el 1. Pobreza y autoempleo no dependen de nadie. `f2_unificar` va el último porque lee los cuatro CSV limpios.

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

## Lo que falta

Cuando existan las bases `staging` y `almacen` y la transformación de carga (`f3_cargar.ktr`), se añade al job entre `f2 Unificar` y `Success`.
