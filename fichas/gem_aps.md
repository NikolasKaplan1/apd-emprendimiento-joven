# GEM · Encuesta a la población adulta (APS)

El Global Entrepreneurship Monitor pregunta cada año a miles de adultos de cada país si están montando una empresa, si tienen miedo a fracasar, etc. Los ficheros están en [gemconsortium.org/data/sets?id=aps](https://www.gemconsortium.org/data/sets?id=aps).

## Ficheros

| Carpeta en `datos/originales/` | Qué trae | Periodo |
|---|---|---|
| `gem_aps_persona_ue/` | **Una fila por encuestado** de la UE, con 18 columnas (edad, tramo de edad, sexo, estudios, renta, si emprende, sector, motivación, miedo a fracasar, peso muestral) y `diccionario_columnas.csv` con el significado de cada código | 2019-2022 |
| `gem_aps_persona_mundo/` | **Una fila por encuestado** de todos los países, tal cual lo da el GEM, con entre 258 y 500 columnas según el año | 2015-2022 |
| `gem_aps_pais/` | Un CSV por año con los indicadores por país | 2019-2022 |
| `gem_indicadores_pais/` | Indicadores clave por país (TEA, miedo a fracasar, oportunidades…) del export de [key-aps](https://www.gemconsortium.org/data/key-aps) y su diccionario | 2001-2025 |

El GEM publica los datos por persona con unos 3 años de retraso, y el último publicado es **2022** (comprobado el 05/11/2026).

### Por persona, UE (`gem_aps_persona_ue/`)

Vienen en `.sav` (SPSS), que Pentaho no lee. `scripts/gem_sav_a_csv.py` los pasa a CSV, quedándose con los países de la UE y 18 columnas, sin limpiar nada.

**Comprobación hecha.** Con los pesos sale la misma TEA de España que publica el GEM: 6,15 % (2019), 5,19 % (2020), 5,52 % (2021) y 5,96 % (2022).

### Por persona, mundo (`gem_aps_persona_mundo/`)

Pesan entre 118 y 179 MB, así que **no están en GitHub** (`.gitignore`). Se consiguen con un solo comando, desde la raíz del repositorio:

```bash
python3 scripts/descargar_gem_aps.py
```

El GEM publica cada año en [gemconsortium.org/data/sets?id=aps](https://www.gemconsortium.org/data/sets?id=aps) como un zip con un `.sav`, **sin registro**. El script baja los 8 zip (unos 200 MB), pasa cada `.sav` a CSV tal cual con `pyreadstat` y lo guarda con el nombre que busca `pentaho/f1_limpiar_gem_persona.ktr` (parámetro `DATA_DIR`). El de 2018 trae textos en `latin1` y el script lo lee así. Tarda unos 7 minutos.

**Comprobación hecha (07/12/2026).** Con las versiones de Python y de las librerías con las que lo probamos, los 8 CSV que genera son idénticos, byte a byte, a los que usamos en el trabajo, así que el job da los mismos resultados.

| Año | Fichero | Encuestados | De España | Países |
|---|---|---|---|---|
| 2015 | `GEM 2015 APS Global Individial Data.csv` | 181.281 | 24.300 | 60 |
| 2016 | `GEM 2016 APS Global - Individual Level Data.csv` | 194.824 | 22.000 | 65 |
| 2017 | `GEM 2017 APS Global Individual Level Data_1April2021.csv` | 174.128 | 23.400 | 54 |
| 2018 | `GEM 2018 APS Global Individual Level Data.csv` | 162.077 | 23.100 | 49 |
| 2019 | `GEM 2019 APS Global Individual Level Data_30Jan2021.csv` | 163.006 | 23.300 | 50 |
| 2020 | `GEM 2020 APS Global Individual Level Data_Jan2022.csv` | 141.403 | 26.075 | 43 |
| 2021 | `GEM 2021 APS Global Individual Level Data_8Dec2025.csv` | 154.397 | 31.785 | 47 |
| 2022 | `2022 GEM APS Global Individual Level_9Feb2023.csv` | 171.768 | 36.235 | 48 |
| | **Total** | **1.342.884** | | |

El de 2020 tiene 469 columnas y los nombres en minúsculas (`knowenyy`, `teayy`). Para los 10 países da la misma TEA ponderada que `gem_aps_persona_ue_2020.csv` (diferencia máxima 0,0000), así que la serie 2015-2022 sale entera de la versión mundial.

`f1_limpiar_gem_persona.ktr` (antes `GEM_unificar_anios.ktr`) se queda con estas 14 columnas y les quita el sufijo del año.

| Columna | Qué es |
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

### Las dos versiones por persona

| | `gem_aps_persona_ue/` | `gem_aps_persona_mundo/` |
|---|---|---|
| Años | 2019-2022 | 2015-2022 |
| Países | Solo la UE | Todo el mundo |
| Columnas | Sector (`TEAISIC4_1D`), motivación, empleo creado, tramo de edad (`age9c`) y 14 más | `KNOWEN`, `OPPORT`, `GEMOCCU` y 11 más |

**Decidido (13/11).** El bloque 1 usa solo la mundial, que ya da los 8 años con las mismas columnas. La de la UE se queda para el sector (`TEAISIC4_1D`) de la versión 2 del almacén.

## Problemas ya vistos (para el Apartado 4)

| Problema | Dónde | Tarea |
|---|---|---|
| El `.sav` de 2020 trae los nombres de columna en minúsculas y los demás no | UE | Errores e integración |
| En 2018 las columnas acaban en `18` (`TEA18`) y en el resto en `yy` (`TEAyy`). `f1_limpiar_gem_persona.ktr` ya las renombra | Mundo | Integración |
| En `gem_aps_pais` las columnas cambian de nombre cada año (`Bstart22`, `Bstart21`…) | País | Integración |
| Falta la renta (`GEMHHINC`) en cerca del 24 % de las filas (UE) y en un 16-21 % (mundo). `OPPORT` falta en un 15-22 % | Persona | Faltantes |
| `weight` vacío en 5 filas de 2015, 75 de 2016 y 178 de 2017 | Mundo | Faltantes |
| `FRFAIL` y `TEA` no tienen ningún vacío. Hay que mirar en el diccionario si los que no contestan vienen como 0 | Mundo | Errores |
| `age` y `age9c` dan casi la misma información | UE | Redundancia |
| Vienen todos los países del mundo y hay que filtrar Europa | Mundo | Redundancia |
| 42 personas de 2021 con un peso casi cero (`1.2228598777642573e-15`), en notación científica | Mundo | Atípicos |
| Pesos de hasta 16,56 y personas de hasta 97 (UE) o 99 años (mundo) | Persona | Atípicos |
| España tiene más encuestados en 2021 y 2022 (unos 32.000 y 36.000 frente a unos 23.000). Hay que usar `weight` para que no pese de más | Mundo | Validación |
| Los números vienen con decimal (`2015.0`, `1.0`) | Persona | Errores |
| Grecia es `GR`, y en Eurostat es `EL` | Todas | Integración |
