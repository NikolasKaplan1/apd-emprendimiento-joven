# Bloque 3 · Autoempleo

**Quién lo hace.** Rares

## Tareas

Una fila por tarea. Si una no aplica a estos datos, se apunta igual con la comprobación que lo demuestra.

| Tarea | Qué se encontró | Paso de Pentaho | Filas antes → después | Decisión y por qué |
|---|---|---|---|---|
| T1 errores | | | | |
| T2 faltantes | | | | |
| T3 redundancia | **Columnas que no aportan nada.** `DATAFLOW`, `LAST UPDATE`, `freq`, `unit` y `CONF_STATUS` tienen el mismo valor en las 340.086 filas de `lfsa_egaps` (o van vacías). *Pendiente*, la comparación de autónomos jóvenes entre `yth_empl_040` y `lfsa_egaps` | `T3 quitar columnas lfsa` (*Select values*, pestaña *Remove*) | 340.086 → 340.086 filas, 12 → 7 columnas | Se quitan porque una columna con un único valor no da información. La unidad (miles) se vuelve a poner al final como constante en `unidad` (C11) |
| T4 características | | | | |
| T5 enriquecer | | | | |
| T6 atípicos | | | | |
| T7 validar | | | | |

## Selección de filas

No es una tarea del A4, sino quedarse con lo que usa el bloque (criterios C1 y C4). Se hace con tres *Filter rows* seguidos, uno por condición, para ver cuántas filas quita cada uno.

| Paso de Pentaho | Condición | Filas antes → después |
|---|---|---|
| `leer_lfsa_egaps` | Lee el CSV entero | 340.087 líneas (con la cabecera) → 340.086 filas |
| `Filtrar tipo de trabajador` | `wstatus` IN LIST `SELF;EMP` (autónomos y ocupados) | 340.086 → 83.770 |
| `Filtrar edades` | `age` IN LIST `Y20-24` … `Y60-64` y `Y15-64` | 83.770 → 24.058 |
| `Filtrar paises` | `geo` IN LIST de los 10 países y `EU27_2020` | 24.058 → 7.259 |

Los años no se filtran porque el fichero ya trae solo 2015-2025 (comprobado). `leer_yth_empl_040` lee 41.260 líneas → 41.259 filas.

Capturas en `bloque-3/`: `p1_preview_lfsa_en_bruto.png`, `p1_lecturas_step_metrics.png`, `p2_preview_tras_filtros.png` y `p2_filtros_step_metrics.png`.

## Decisiones del bloque

Se pasan a `DECISIONES.md` al juntar los bloques.

| Fecha | Decisión | Por qué | Quién |
|---|---|---|---|
| 07/11 | Tres *Filter rows* seguidos en vez de uno con tres condiciones | Se ve cuántas filas quita cada filtro, y es más fácil de revisar | Rares |
| 07/11 | El autor va en *Extended description* | *Created by* no se puede editar con `.ktr` sueltos (sin repositorio de Pentaho) | Rares |
