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

## Integración

| `.ktr` | Qué hace | Autor |
|---|---|---|
| `GEM_unificar_anios` | Lee los siete años de `gem_aps_persona_mundo/`, se queda con 14 columnas, les quita el sufijo del año (`TEAyy`, `TEA18` → `TEA`) y escribe `datos/intermedios/GEM_unificado.csv` (1.201.481 filas) | Germán |

El parámetro `DATA_DIR` es la carpeta de los CSV y por defecto apunta a `datos/originales/gem_aps_persona_mundo/`. Pentaho busca cada columna **por su nombre en la cabecera**, no por su posición, y eso importa porque `gender` es la columna 148 en 2015 y la 10 en 2019.

## Limpieza (F1)

Un `.ktr` por bloque, que lee sus fuentes, las limpia de una tirada y escribe un CSV en `datos/limpios/` con el formato largo común. Lo que hace cada paso, las filas antes y después y las decisiones están en [`evidencias/`](EVIDENCIAS.md).

| `.ktr` | Qué hace | Salida | Autor |
|---|---|---|---|
| `f1_limpiar_autoempleo` | Bloque 3. Autónomos, ocupados y tasa de autoempleo de 2015 a 2025, de `lfsa_egaps` y `yth_empl_040`. Suma los tramos de edad, compara las dos fuentes (tarea de redundancia) y marca los atípicos | `autoempleo.csv` (3.267 filas) | Rares |

## Comprobación

`python3 scripts/validar_ktr.py`, desde la raíz del repositorio, ejecuta cada `.ktr` con `pan.sh` y compara, paso a paso, las filas que lee Pentaho con las que tiene el fichero. A 06/11/2026 son **14 `.ktr` y 73 pasos, todo cuadra y sin errores**. Los `.ktr` que leen ficheros grandes necesitan descargarlos antes (ver [`fichas/README.md`](../fichas/README.md)). Un paso que no recibe ninguna fila, como la salida de errores de un *Data validator* sin errores, cuenta como correcto.

Los dos gráficos de atípicos de cada bloque (tarea T6) se dibujan con `scripts/grafico_caja.py`, porque Pentaho no hace gráficos de caja. Por ejemplo, `python3 scripts/grafico_caja.py datos/limpios/autoempleo.csv tasa_autoempleo --bloque 3`. Usa los mismos límites de 1,5 × RIC que el paso de atípicos de Pentaho y guarda las imágenes en `evidencias/`.
