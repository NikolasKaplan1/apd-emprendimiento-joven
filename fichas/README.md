# Fuentes de datos

Todo lo que hemos reunido en la exploración (F0), tal cual lo dan las fuentes y sin limpiar. Los datos están en `datos/originales/<carpeta>/`, cada fuente tiene aquí su **ficha** (qué trae cada fichero, años, columnas, licencia y problemas detectados para el Apartado 4) y casi todas tienen un **script** en `scripts/` para volver a descargarla.

## Índice

| Fuente | Carpeta en `datos/originales/` | Ficha | Cómo se consigue | La encontró |
|---|---|---|---|---|
| GEM, encuesta a adultos (APS), por persona, UE 2019-2022 | `gem_aps_persona_ue/` | [gem_aps](gem_aps.md) | `.sav` del GEM pasado a CSV con `scripts/gem_sav_a_csv.py` | Rares |
| GEM, encuesta a adultos (APS), por persona, mundo 2015-2022 | `gem_aps_persona_mundo/` | [gem_aps](gem_aps.md) | CSV descargados a mano del GEM | Germán |
| GEM, encuesta a adultos (APS), por país | `gem_aps_pais/`, `gem_indicadores_pais/` | [gem_aps](gem_aps.md) | Descarga a mano del GEM | Rares |
| GEM, encuesta a expertos (NES) | `gem_nes/` | [gem_nes](gem_nes.md) | `scripts/descargar_gem_nes.sh` | Rares |
| Eurostat | `eurostat/` | [eurostat](eurostat.md) | `scripts/descargar_eurostat.sh` | Rares |
| INE | `ine/` | [ine](ine.md) | `scripts/descargar_ine.sh` | Rares |
| Ministerio de Trabajo | `ministerio_trabajo/` | [ministerio_trabajo](ministerio_trabajo.md) | `scripts/descargar_ministerio_autonomos.sh` | Rares |
| Seguridad Social | `seguridad_social/` | [seguridad_social](seguridad_social.md) | `scripts/descargar_seguridad_social.sh` | Rares |
| Banco Mundial | `banco_mundial/` | [banco_mundial](banco_mundial.md) | `scripts/descargar_banco_mundial.sh` | Rares |
| OCDE | `ocde/` | [ocde](ocde.md) | `scripts/descargar_ocde.sh` | Rares |
| Wikidata | `wikidata/` | [wikidata](wikidata.md) | `scripts/descargar_wikidata_paises.sh` | Rares |

Los scripts se lanzan **desde la raíz del repositorio** (por ejemplo, `bash scripts/descargar_ine.sh`).

## Qué pregunta responde cada fuente

| Pregunta | Fuente y fichero | Hasta |
|---|---|---|
| ¿Se emprende más o menos en España que en otros países de la UE? (P1) | GEM `gem_indicadores_pais` y GEM por persona · Banco Mundial `SL.EMP.SELF.ZS` | 2025 |
| ¿Sobreviven las empresas? (P2) | Eurostat `bd_size`, `bd_l_form` · INE `dirce_empresas_antiguedad_estrato_3953` · Ministerio `AUT-12` | 2024-2026 |
| **¿Le compensa a un joven ser autónomo?** (P3) | Eurostat **`ilc_iw01`** (pobreza de autónomos y asalariados de 16-29) · INE `ees_salario_medio_sexo_edad_28189` · INE sábados, domingos y noches · Ministerio `AUT-11` | 2024-2026 |
| ¿Cuántos jóvenes son autónomos? (P4) | Ministerio `AUT-9` · INE `epa_ocupados_situacion_edad_65129` · Eurostat `yth_empl_040` · GEM por persona | 2026 |
| Hombres y mujeres (P5) | Casi todas tienen sexo · INE `dirce_persona_fisica_sexo_estrato_30156` | 2025-2026 |
| ¿En qué sectores? (P6) | Eurostat `lfsa_esgan2` (15-24 por sector) · Ministerio `AUT-9` | 2025-2026 |
| ¿Influyen los estudios? (P7) | Eurostat `lfsa_esgaed`, `yth_empl_040` · GEM por persona | 2025 |
| Financiación y formación (P8) | GEM NES `gem_nes_expertos_pais` | 2025 |
| ¿Por qué se emprende y qué frena? | Eurostat `lfso_17*` (módulo de 2017, sin edad) · GEM por persona (`OPPORT`, `FRFAIL`, `SUSKIL`) | 2017-2022 |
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

## Ficheros que no están en GitHub

Pasan de 45 MB, y GitHub avisa a partir de 50 MB y rechaza a partir de 100. Están en el `.gitignore` de la raíz. Para tenerlos, desde la raíz del repositorio:

| Fichero | Cómo |
|---|---|
| `eurostat/bd_size.csv`, `eurostat/ilc_li04.csv` | `bash scripts/descargar_eurostat.sh` |
| `ine/dirce_empresas_ccaa_actividad_estrato_73020.csv` | `bash scripts/descargar_ine.sh` |
| `ocde/tie_altas_bajas_quiebras.csv` | `bash scripts/descargar_ocde.sh` |
| `gem_aps_persona_mundo/` (7 CSV de 118 a 179 MB) | A mano, ver la [ficha del GEM](gem_aps.md) |
