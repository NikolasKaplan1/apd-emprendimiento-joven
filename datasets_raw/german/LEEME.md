# Datos recopilados por Germán

Los microdatos del GEM por persona (encuesta a la población adulta, APS) de **2015 a 2022**, con todos los países del mundo, y una transformación de Pentaho que junta los siete años en una sola tabla con las mismas columnas.

## Ficheros

| Carpeta | Qué trae |
|---|---|
| `gem_aps_global/` | Un CSV por año, tal cual lo da el GEM. Una fila por encuestado y entre 258 y 500 columnas según el año |
| `pentaho/GEM_unificar_anios.ktr` | Lee los siete CSV, se queda con 14 columnas, iguala sus nombres y escribe `GEM_unificado.csv` |

| Año | Fichero | Encuestados | De España | Países |
|---|---|---|---|---|
| 2015 | `GEM 2015 APS Global Individial Data.csv` | 181.281 | 24.300 | 60 |
| 2016 | `GEM 2016 APS Global - Individual Level Data.csv` | 194.824 | 22.000 | 65 |
| 2017 | `GEM 2017 APS Global Individual Level Data_1April2021.csv` | 174.128 | 23.400 | 54 |
| 2018 | `GEM 2018 APS Global Individual Level Data.csv` | 162.077 | 23.100 | 49 |
| 2019 | `GEM 2019 APS Global Individual Level Data_30Jan2021.csv` | 163.006 | 23.300 | 50 |
| 2021 | `GEM 2021 APS Global Individual Level Data_8Dec2025.csv` | 154.397 | 31.785 | 47 |
| 2022 | `2022 GEM APS Global Individual Level_9Feb2023.csv` | 171.768 | 36.235 | 48 |
| | **Total** | **1.201.481** | | |

**Falta 2020.** En `datasets_raw/rares/gem_por_persona/` está 2020, pero solo con países de la UE y otras columnas.

## Cómo conseguir los CSV

Pesan entre 118 y 179 MB cada uno, y GitHub rechaza los ficheros de más de 100 MB, así que **no están en el repositorio**. Se descargaron a mano el 30/10/2026 de la página de datos del GEM ([gemconsortium.org/data/sets?id=aps](https://www.gemconsortium.org/data/sets?id=aps)) y se guardan en `gem_aps_global/` sin cambiarles el nombre, porque el `.ktr` los busca así.

> ⚠️ **Germán, confirma el enlace exacto** de donde bajaste los CSV y si hace falta registrarse, para que cualquiera pueda reproducirlo.

## La transformación `GEM_unificar_anios.ktr`

```mermaid
flowchart LR
    A["CSV 2015 … CSV 2022<br/>(7 lecturas)"] --> B["Unificar 2015 … 2022<br/>(Select values)"]
    B --> C["GEM unificado<br/>(Text file output)"]
```

- Cada año se lee con un **CSV file input** y pasa por un **Select values** que deja solo las 14 columnas y les quita el sufijo del año. Las siete ramas se juntan en el **Text file output**.
- El parámetro `DATA_DIR` es la carpeta de los CSV. Por defecto apunta a `gem_aps_global/` con una ruta relativa, así que se abre en Spoon y funciona sin tocar nada.
- Pentaho busca cada columna **por su nombre en la cabecera**, no por su posición. Eso importa, porque `gender` es la columna 148 en 2015 y la 10 en 2019.

| Columna de salida | Qué es |
|---|---|
| `ctryalp`, `country` | País (código de dos letras y código numérico del GEM) |
| `yrsurv` | Año de la encuesta |
| `gender`, `age` | Sexo y edad |
| `GEMEDUC`, `GEMHHINC`, `GEMOCCU` | Estudios, renta del hogar y ocupación |
| `KNOWEN` | Conoce a alguien que ha emprendido en los últimos 2 años |
| `OPPORT` | Ve buenas oportunidades para emprender en su zona |
| `SUSKIL` | Cree que tiene los conocimientos para emprender |
| `FRFAIL` | El miedo a fracasar le frena |
| `TEA` | Está emprendiendo (actividad emprendedora en fase inicial) |
| `weight` | Peso muestral |

**Comprobación (06/11/2026).** Ejecutado con `pan.sh` con los siete ficheros completos. Cada lectura escribe exactamente las filas de su fichero, contadas aparte con Python, y la salida tiene **1.201.481 filas sin errores**. Tarda unos 7 segundos.

## Problemas ya vistos (para el Apartado 4)

| Problema | Tarea |
|---|---|
| En 2018 las columnas acaban en `18` (`TEA18`) y en el resto en `yy` (`TEAyy`). El `.ktr` ya las renombra | Integración |
| En 2021 hay 42 personas con un peso casi cero (`1.2228598777642573e-15`), escrito en notación científica | Atípicos |
| `weight` vacío en 5 filas de 2015, 75 de 2016 y 178 de 2017 | Faltantes |
| Falta la renta (`GEMHHINC`) en un 16-21 % de las filas y `OPPORT` en un 15-22 % | Faltantes |
| `FRFAIL` y `TEA` no tienen ningún vacío. Hay que mirar en el diccionario del GEM si los que no contestan vienen como 0 | Errores |
| Edades de hasta 99 años | Atípicos |
| España tiene más encuestados en 2021 y 2022 (unos 32.000 y 36.000 frente a unos 23.000). Hay que usar `weight` para que no pese de más | Validación |
| Vienen todos los países del mundo y hay que filtrar Europa | Reducción |
| Los números vienen con decimal (`2015.0`, `1.0`) | Errores |

## Para poner en común

| Tema | Germán (`german/`) | Rares (`rares/gem_por_persona/`) |
|---|---|---|
| Años | 2015-2019, 2021 y 2022 | 2019-2022 |
| Países | Todo el mundo | Solo la UE |
| Formato de partida | CSV del GEM | `.sav`, pasado a CSV con Python |
| Columnas | `KNOWEN`, `OPPORT`, `GEMOCCU` y 11 más | Sector (`TEAISIC4_1D`), motivación, empleo creado, tramo de edad (`age9c`) y 14 más |

Se pueden juntar los dos. Del de Germán sale la serie larga desde 2015 y del de Rares el año 2020 y el sector.
