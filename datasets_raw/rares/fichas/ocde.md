# OCDE · Indicadores rápidos de emprendimiento

*Timely Indicators of Entrepreneurship* (`DSD_TIE@DF_TIE`). Son altas, bajas y quiebras de empresas, mensuales o trimestrales, más recientes que la demografía anual de Eurostat. Se descarga con `scripts/descargar_ocde.sh` desde la [API SDMX de la OCDE](https://sdmx.oecd.org/public/rest/) y se queda con los datos nacionales de países europeos desde 2015.

## Ficheros

| Fichero | Qué trae | Periodo |
|---|---|---|
| `tie_altas_bajas_quiebras.csv` | `ENTRIES`, `EXITS` y `BANKRUPTCIES` por país, sector, tamaño y forma jurídica | 2015 a 2026-Q2, España hasta 2025-Q2 |

## Problemas ya vistos (para el Apartado 4)

| Problema | Tarea |
|---|---|
| Frecuencias mezcladas (`FREQ` mensual y trimestral) | Transformación |
| Cada dimensión viene dos veces, en código y en etiqueta | Redundancia |
| Cada país usa su propia definición. Unos cuentan nacimientos de empresas y otros creaciones, que es un concepto más amplio | Validación. Se compara la evolución dentro de cada país, no el nivel entre países |
| Muchas celdas sin valor | Faltantes |
