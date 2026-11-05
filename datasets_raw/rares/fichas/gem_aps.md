# GEM · Encuesta a la población adulta (APS)

El Global Entrepreneurship Monitor pregunta cada año a miles de adultos de cada país si están montando una empresa, si tienen miedo a fracasar, etc. Los ficheros están en [gemconsortium.org/data/sets?id=aps](https://www.gemconsortium.org/data/sets?id=aps).

## Ficheros

| Carpeta | Qué trae | Periodo |
|---|---|---|
| `gem_por_persona/` | **Una fila por encuestado** de la UE (edad, sexo, estudios, renta, si emprende, sector, miedo a fracasar, peso muestral) y `diccionario_columnas.csv` con el significado de cada código | 2019-2022 |
| `gem_por_pais/` | Un CSV por año con los indicadores por país | 2019-2022 |
| `gem_indicadores_pais/` | Indicadores clave por país (TEA, miedo a fracasar, oportunidades…) del export de [key-aps](https://www.gemconsortium.org/data/key-aps) y su diccionario | 2001-2025 |

Los datos por persona vienen en `.sav` (SPSS), que Pentaho no lee. `scripts/gem_sav_a_csv.py` los pasa a CSV, quedándose con los países de la UE y 18 columnas, sin limpiar nada. El GEM publica los datos por persona con unos 3 años de retraso, y el último publicado es **2022** (comprobado el 05/11/2026).

**Comprobación hecha.** Con los pesos de `gem_por_persona` sale la misma TEA de España que publica el GEM: 6,15 % (2019), 5,19 % (2020), 5,52 % (2021) y 5,96 % (2022).

## Problemas ya vistos (para el Apartado 4)

| Problema | Tarea |
|---|---|
| El `.sav` de 2020 trae los nombres de columna en minúsculas y los demás no | Errores e integración |
| En `gem_por_pais` las columnas cambian de nombre cada año (`Bstart22`, `Bstart21`…) | Integración |
| Falta la renta (`GEMHHINC`) en cerca del 24 % de las filas por persona | Faltantes |
| `age` y `age9c` dan casi la misma información | Redundancia |
| Pesos de hasta 16,56 y personas de hasta 97 años | Atípicos |
| Grecia es `GR`, y en Eurostat es `EL` | Integración |
