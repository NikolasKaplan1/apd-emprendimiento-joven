# Datos recopilados por Rares

Todo lo que he encontrado para el trabajo, tal cual lo dan las fuentes y sin limpiar, para ponerlo en común con lo de los demás. Cada fuente tiene su **ficha** en `fichas/`, con qué trae cada fichero, los años que cubre y los problemas que ya se ven para el Apartado 4. También tiene su **script** en `scripts/` para volver a descargarla.

## Qué pregunta responde cada fuente

| Pregunta | Fuente y fichero | Hasta |
|---|---|---|
| ¿Cuánto se emprende en España y en Europa? (P1) | GEM `gem_indicadores_pais`, Banco Mundial `SL.EMP.SELF.ZS` | 2025 |
| ¿Sobreviven las empresas? (P2) | Eurostat `bd_size`, `bd_l_form` · INE `dirce_empresas_antiguedad_estrato_3953` · Ministerio `AUT-12` | 2024-2026 |
| **¿Le compensa a un joven ser autónomo?** (P3) | Eurostat **`ilc_iw01`** (pobreza de autónomos y asalariados de 16-29) · INE `ees_salario_medio_sexo_edad_28189` · INE sábados, domingos y noches · Ministerio `AUT-11` | 2024-2026 |
| ¿Cuántos jóvenes son autónomos? (P4) | Ministerio `AUT-9` · INE `epa_ocupados_situacion_edad_65129` · Eurostat `yth_empl_040` · GEM por persona | 2026 |
| Hombres y mujeres (P5) | Casi todas tienen sexo · INE `dirce_persona_fisica_sexo_estrato_30156` | 2025-2026 |
| ¿En qué sectores? (P6) | Eurostat `lfsa_esgan2` (15-24 por sector) · Ministerio `AUT-9` | 2025-2026 |
| ¿Influyen los estudios? (P7) | Eurostat `lfsa_esgaed`, `yth_empl_040` · GEM por persona | 2025 |
| Financiación y formación (P8) | GEM NES `gem_nes_expertos_pais` | 2025 |
| ¿Por qué se emprende y qué frena? | Eurostat `lfso_17*` (módulo de 2017, sin edad) | 2017 |
| Comunidad autónoma | Ministerio `AUT-6_2` · Seguridad Social · INE DIRCE `73020` | 2026 |
| IA en empresas (atributo) | Eurostat `isoc_eb_ai` | 2025 |
| Contexto | Eurostat paro, NEET, salario mínimo y población · Banco Mundial PIB y crédito · OCDE altas y quiebras | 2024-2026 |
| Cruzar países y enriquecer | Wikidata `paises_europa` | |

## Cómo abrir cada fuente en Pentaho

| Fuente | Paso de Pentaho | Separador | Codificación | Ojo |
|---|---|---|---|---|
| Eurostat, OCDE, GEM, Wikidata | CSV file input | `,` | UTF-8 | |
| INE | CSV file input | `;` | UTF-8 | Decimales con coma y miles con punto (`3.360,5`) |
| Seguridad Social | Text file input | `;` | ISO-8859-1 | Título y línea vacía antes de la cabecera, así que **2** líneas de cabecera. Formato `mixed` |
| Banco Mundial | Text file input | `,` | UTF-8 | 4 líneas de título, pero en Pentaho son **3** de cabecera porque las vacías no cuentan. Un año por columna. `metadatos_paises.csv` tiene saltos de línea dentro de campos |
| Ministerio de Trabajo | Microsoft Excel input | | | Motor **POI Streaming** (el normal pierde filas). Cabecera en dos filas y columnas vacías intercaladas |

## Transformaciones de exploración (`pentaho/`)

Un `.ktr` por fuente, con un paso de lectura por fichero, para abrir cualquier dato en Spoon y hacer *Preview*. **No limpian nada**: es la fase de exploración. Todo se lee como texto (salvo la Seguridad Social), para ver los datos tal cual. Los tipos se fijan al limpiar.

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

Usan rutas relativas (`${Internal.Entry.Current.Directory}`), así que abren igual en cualquier ordenador.

**Comprobación.** `python3 scripts/validar_ktr.py` ejecuta cada `.ktr` con `pan.sh` y compara, paso a paso, las filas que lee Pentaho con las que tiene el fichero. A 05/11/2026 son 58 pasos y 4.879.654 filas, todo cuadra y sin errores. Los `.ktr` que leen los 4 ficheros grandes necesitan descargarlos antes (ver abajo).

## Ficheros que no están en GitHub

Pasan de 45 MB, y GitHub avisa a partir de 50 MB y rechaza a partir de 100. Para tenerlos, desde esta carpeta:

| Fichero | Comando |
|---|---|
| `eurostat/bd_size.csv`, `eurostat/ilc_li04.csv` | `bash scripts/descargar_eurostat.sh` |
| `ine/dirce_empresas_ccaa_actividad_estrato_73020.csv` | `bash scripts/descargar_ine.sh` |
| `ocde/tie_altas_bajas_quiebras.csv` | `bash scripts/descargar_ocde.sh` |

## Propuestas para decidir juntos

| Propuesta | Por qué |
|---|---|
| Usar a la vez el GEM por persona y por país, integrados por Territorio y Año | Lo dijo la profesora el 30/10 |
| Periodo común de partida 2019-2022, alargado por país con fuentes que tengan datos reales | El GEM por persona acaba en 2022 y la profesora ve difícil interpolar cuatro años |
| Contar la historia con `ilc_iw01` | En 2024, en España, un autónomo de 16 a 29 años tenía un 23,8 % de riesgo de pobreza y un asalariado de su edad un 8,5 %. En la UE, un 24,0 % y un 7,7 % |
| Añadir la comunidad autónoma como dimensión (solo España) | Ministerio y Seguridad Social la dan hasta 2026 |
| No usar los días ni el coste de abrir una empresa del Banco Mundial | Salían del informe *Doing Business*, que se cerró en 2021 |

## Pendiente

- **Encuesta SAFE del BCE** (financiación de pymes). La API devolvía error 503 el 05/11 y hay que reintentarlo.
- Confirmar la escala de las notas del GEM NES en su metodología.
- El dato de 2025 de `ilc_iw01` para autónomos jóvenes de España cae de golpe (de 23,8 % a 11,1 %). Revisarlo como posible atípico.
