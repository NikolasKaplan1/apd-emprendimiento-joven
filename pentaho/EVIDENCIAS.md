# Evidencias del Apartado 4

Cada bloque apunta lo que hace en su propio archivo, para que las ramas no choquen al juntarlas.

| Bloque | Archivo |
|---|---|
| 1 · GEM por persona | [`evidencias/bloque-1.md`](evidencias/bloque-1.md) |
| 2 · Riesgo de pobreza, Tiempo y Perfil | [`evidencias/bloque-2.md`](evidencias/bloque-2.md) |
| 3 · Autoempleo | [`evidencias/bloque-3.md`](evidencias/bloque-3.md) |
| 4 · GEM por país y Territorio | [`evidencias/bloque-4.md`](evidencias/bloque-4.md) |
| Unificación (`f2_unificar`), entre los cuatro | [`evidencias/f2.md`](evidencias/f2.md), con sus capturas en `evidencias/f2/` |
| Trabajo `cargar_todo.kjb` | [`evidencias/job.md`](evidencias/job.md), con sus capturas en `evidencias/job/` |
| Carga en MySQL (`f3_cargar_staging` y `f4_cargar_almacen`) | [`evidencias/f3.md`](evidencias/f3.md), con sus capturas en `evidencias/f3/` |
| Atípicos con varias variables (Isolation Forest, LOF y DBSCAN), opcional | [`evidencias/atipicos.md`](evidencias/atipicos.md), con sus gráficos y tablas en `evidencias/atipicos/` |

Los dos gráficos de atípicos de cada bloque van en la misma carpeta, como `bloque-N_<dato>_caja.png` y `bloque-N_<dato>_lineas.png`. De aquí sale el Apartado 4 de la memoria.

## Las tareas del Apartado 4, bloque a bloque

Para ver de un vistazo que no falta ninguna. El detalle, con cifras y capturas, está en el archivo de cada bloque.

### Tarea 1 · Extraer, fusionar, seleccionar y filtrar

| Qué pide | Dónde lo hacemos |
|---|---|
| Conectar con **ficheros** | Todos los `f1_` y `f2` leen CSV con *CSV file input* (el GEM por persona sale de un `.sav` que pasamos a CSV con Python, porque Pentaho no lee ese formato) |
| Conectar con una **BD** | `f4_cargar_almacen` lee la base `staging` con cuatro *Table input* |
| Conectar con un **servicio web** | El job consulta Wikidata por SPARQL con una entrada *HTTP* ([`job.md`](evidencias/job.md)) |
| **Fusionar** fuentes | Bloque 3, `yth_empl_040` con `lfsa_egaps` (*Stream lookup*). Bloque 4, el GEM con Wikidata (*Stream lookup*). `f2`, los cuatro bloques en una tabla |
| **Seleccionar, filtrar y ordenar** | En los cuatro bloques (*Select values*, *Filter rows* y *Sort rows*) y en `f2` |

### Tarea 2 · Las siete tareas obligatorias

| Tarea | Bloque 1 · GEM por persona | Bloque 2 · Pobreza | Bloque 3 · Autoempleo | Bloque 4 · GEM por país y Territorio |
|---|---|---|---|---|
| T1 Corregir errores | Formatos que cambian entre años (`2019.0`, sexo `1.0`/`2.0`) | `EL` → `GR`, `EU27_2020` → `EU27`, sexo y tipo de trabajador a palabras | Los mismos códigos que el bloque 2 | Nombres del GEM en inglés, `EL`, año como texto y Países Bajos `Q29999` → `Q55` |
| T2 Faltantes | Filas sin peso, sexo o edad. Luxemburgo sin edad desde 2018 | 94 vacíos a nulo, 205 con bandera `u` | 111 vacíos a nulo y una fila que falta | Países Bajos 2024 y Grecia 2025 no existen |
| T3 Redundancia | De más de 250 columnas a 14 | 5 columnas que no cambian | 5 columnas que no cambian, y `yth_empl_040` frente a `lfsa_egaps` (dan lo mismo) | 15 de 18 columnas fuera, países repetidos en Wikidata |
| T4 Características | TEA ponderada y grupos de edad (*binning*) | Grupo de edad, unidad y fuente | `tasa_autoempleo` derivada y grupos de edad (*binning*) | Columnas fijas para el formato común |
| T5 Enriquecer | No aplica, se justifica | No aplica, se justifica | No aplica, se justifica | Coordenadas, capital, nombre en inglés e id de Wikidata |
| T6 Atípicos | 0 con 1,5 × RIC | 0 | 0 | 0 |
| T7 Validar | Rango, encuestados y país en la tabla de referencia | Porcentajes entre 0 y 100 | Rango, y joven + adulto = todos | Códigos, latitudes y la TEA de España |

`f2_unificar` añade dos validaciones al juntar los bloques. Cuenta las celdas con dato de cada medida y compara la TEA calculada con la publicada (67 de 75 a menos de una décima, y las 8 restantes explicadas).

**Atípicos clasificados por tipo.** Con una sola variable (la T6, 1,5 × RIC y `sexo = total`) ningún bloque tiene atípicos, así que en la T6 no hay nada que clasificar. Lo comprobamos igual, porque la profesora pidió mirarlo aunque no salga ninguno. Los que sí salen están en el análisis con varias variables, y allí cada uno lleva su tipo de clase ([`atipicos.md`](evidencias/atipicos.md), apartado 5).

### Tarea 3 · El flujo de trabajo

`cargar_todo.kjb` lanza todo en orden, desde la consulta a Wikidata hasta el almacén lleno, y se puede relanzar sin duplicar ([`job.md`](evidencias/job.md)).
