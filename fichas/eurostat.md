# Eurostat

Estadísticas oficiales de la UE. Se descargan con `scripts/descargar_eurostat.sh` desde la [API de difusión](https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-introduction) en SDMX-CSV. Todas van desde 2015 y las grandes se recortan a Europa con `scripts/filtrar_eurostat.py`.

## Ficheros

| Fichero | Qué trae | Periodo | Para qué nos sirve |
|---|---|---|---|
| `ilc_iw01` | Riesgo de pobreza de quien trabaja, por edad (16-29, 18-24, 25-29…) y por asalariado (`SAL`) o autónomo (`NSAL`) | 2015-2025 | ¿Qué diferencia de riesgo de pobreza hay entre un joven autónomo y uno asalariado? (P3) |
| `ilc_di05` | Renta media y mediana de asalariados y no asalariados | 2015-2025 | Renta propia frente a ajena (P3). Sin tramo joven, la edad más baja es 16-64 |
| `ilc_li04` | Riesgo de pobreza por situación de actividad | 2015-2025 | Igual que `ilc_di05`, sin tramo joven |
| `lfsa_esgan2` | Autónomos por sector (secciones NACE), sexo y edad (15-24…) | 2015-2025 | En qué sectores emprenden los jóvenes (P6), más reciente que el GEM por persona |
| `lfsa_esgaed` | Autónomos con y sin asalariados por edad y estudios | 2015-2025 | Estudios (P7) |
| `lfsa_egaps` | Ocupados por situación profesional, sexo y edad | 2015-2025 | Denominador para calcular tasas de autoempleo |
| `yth_empl_040` | Autoempleo joven por sexo y estudios | 2015-2025 | Jóvenes autónomos en Europa (P4) |
| `lfso_17sereas` | Módulo 2017. Motivo principal para hacerse autónomo | 2017 | Por qué se emprende. Sin edad, solo sexo |
| `lfso_17sediff` | Módulo 2017. Principal dificultad como autónomo | 2017 | Qué cuesta. Sin edad |
| `lfso_17psobst` | Módulo 2017. Por qué no es autónomo quien querría serlo | 2017 | Qué frena a emprender. Sin edad |
| `lfso_17sephir` | Módulo 2017. Si el autónomo piensa contratar | 2017 | Crecimiento. Sin edad |
| `bd_size` | Altas, bajas y supervivencia de empresas por tamaño y sector | 2015-2024 | Supervivencia (P2). Recortado a secciones y totales NACE |
| `bd_l_form` | Demografía de empresas por forma jurídica y sector | 2015-2024 | Supervivencia de empresas de persona física, que son autónomos |
| `isoc_eb_ai` | Empresas que usan inteligencia artificial | 2021-2025 | Atributo de empresa, como acordamos con el profesor el 16/10 |
| `une_rt_a` | Paro por edad | 2015-2025 | Contexto. Si hay poco empleo, ¿se emprende más? |
| `edat_lfse_20` | Jóvenes que ni estudian ni trabajan (NEET) | 2015-2025 | Contexto joven |
| `demo_pjangroup` | Población por grupo de edad y sexo | 2015-2025 | Para pasar números absolutos a tasas |
| `earn_mw_cur` | Salario mínimo mensual | 2015-S1 a 2026-S2 | Lo que gana como mínimo un asalariado |

## Problemas ya vistos (para el Apartado 4)

| Problema | Ejemplo | Tarea |
|---|---|---|
| Celdas poco fiables marcadas con `u` en `OBS_FLAG` | `ilc_iw01`, autónomos de 18 a 24 en España y toda la UE | Faltantes y validación |
| Salto brusco sospechoso | `ilc_iw01`, autónomos de 16 a 29 en España, de 23,8 % (2024) a 11,1 % (2025) | Atípicos |
| Países y agregados mezclados | `EU27_2020` junto a `ES`, `DE`… | Redundancia |
| Grecia es `EL` aquí y `GR` en el GEM | Todos los ficheros | Errores e integración |
| Códigos en vez de nombres | `SAL`, `NSAL`, `Y16-29`, `ED0-2` | Transformación (tablas de referencia) |
| Datos anuales y semestrales | `earn_mw_cur` va por semestres | Transformación |
