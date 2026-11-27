# Bloque 2 · Riesgo de pobreza, Tiempo y Perfil

**Quién lo hace.** Nikolas

Entrada: `datos/originales/eurostat/ilc_iw01.csv` (47.304 filas, 12 columnas). Transformación: `pentaho/f1_limpiar_pobreza.ktr`. Salidas: `datos/limpios/pobreza.csv` (1.452 filas, 11 columnas), `datos/limpios/tiempo.csv` (11 filas) y `datos/limpios/perfil.csv` (9 filas).

`ilc_iw01` es el porcentaje de trabajadores en riesgo de pobreza. Nos quedamos con los asalariados (`SAL`) y los autónomos (`NSAL`), los dos tramos de edad que usa el grupo (20-29 y 18-64) y nuestros 10 países más la UE, de 2015 a 2025. Salen 11 territorios × 11 años × 3 sexos × 2 tramos × 2 indicadores = 1.452 filas.

## Tareas

Una fila por tarea. Si una no aplica a estos datos, se apunta igual con la comprobación que lo demuestra.

| Tarea | Qué se encontró | Paso de Pentaho | Filas antes → después | Decisión y por qué |
|---|---|---|---|---|
| T1 errores | Eurostat escribe Grecia como `EL` y la UE como `EU27_2020`, el sexo viene como `M/F/T` y el tipo de trabajador como `SAL/NSAL`. Con esos códigos no se puede cruzar con los otros bloques. | `T1-paises`, `T1-sexo`, `T1-indicador` (Value mapper) | 1.452 → 1.452 | Se cambia a `GR`, `EU27`, `hombre/mujer/total`, `pobreza_asalariados` y `pobreza_autonomos`, los mismos códigos que usa el resto del grupo. |
| T2 faltantes | El fichero trae todos los países, edades y tipos de trabajador. Después de filtrar, 94 filas no tienen valor. Además, 205 filas llevan en la bandera una `u` (dato poco fiable): 197 con `u` y 8 con `bu`. | `T2-filtrar` (Filter rows), `T2-vacios a nulo` (Null if), `T2- a numero` (Select values), `T2-fiabilidad` (Regex), `T2-fiable` (Value mapper) | 47.304 → 1.452 | Las 94 filas sin valor se dejan con el valor nulo: no se pone 0 ni una media, porque sería inventarse el dato (C6 y C7). Si la bandera tiene una `u`, la columna `fiable` vale `no`; si no, `si` (C8). La bandera original se guarda en `nota`. |
| T3 redundancia | De las 12 columnas, 5 valen lo mismo en todas las filas (`DATAFLOW`, `LAST UPDATE`, `freq`, `unit` y `CONF_STATUS`). Además, `EMP` (todos los ocupados) mezcla asalariados y autónomos, y el trabajo los compara por separado. | `T3-Columnas` (Select values), `T2-filtrar` | 12 → 7 columnas | Se quitan esas 5 columnas y las filas de `EMP`, porque no hacen falta para las preguntas del trabajo. |
| T4 características | El fichero no dice a qué grupo de edad del trabajo pertenece cada fila, ni la unidad ni de dónde sale el dato. | `T4-grupo de edad`, `T4-tramo` (Value mapper), `T4-constantes` (Add constants) | 1.452 → 1.452 (7 → 11 columnas) | `Y20-29` pasa a `tramo_edad` = 20-29 y `grupo_edad` = joven, y `Y18-64` a 18-64 y todos. Se añade `unidad` = % y `fuente` = ilc_iw01, igual que en los otros bloques. |
| T5 enriquecer | No aplica en este bloque. | — | — | Los datos de fuera (Wikidata) se añaden en el bloque 4. |
| T6 atípicos | Se mira la pobreza de los autónomos jóvenes con `sexo = total`, que es lo que estudia el trabajo. Son 110 valores (121 menos 11 vacíos). P25 = 14,225, P75 = 26,0, RIC = 11,775. Límites: 14,225 − 1,5 × 11,775 = −3,44 y 26,0 + 1,5 × 11,775 = 43,66. El máximo es 40,9 (Polonia, 2022) y el mínimo 2,5 (Eslovaquia, 2025), así que **no hay ningún atípico** | `T6-autonomos jovenes` (Filter rows), `T6-percentiles` (Univariate statistics), `T6-limites` (Calculator), `T6-unir limites` (Join rows), `T6-marcar atipicos` (User defined Java expression) | 110 miradas, 0 atípicos | Si hubiera alguno, se marcaría con `atipico` en `nota`, sin borrarlo. Los límites se calculan solo con `sexo = total`, la misma regla que los otros bloques (ver las decisiones del 13/11). Antes se mezclaban los tres sexos (269 valores) y tampoco salía ningún atípico. España (autónomos jóvenes, total) baja de 22,7 % en 2024 a 10,4 % en 2025. Es un cambio grande, pero está dentro de los límites y Eurostat no le pone bandera, así que se deja como está |
| T7 validar | Todos los valores tienen que estar entre 0 y 100, porque son porcentajes. | `T7-validar` (Data validator), errores a `T7 fuera de rango` | 1.452 bien, 0 fuera | Todas las filas pasan. Comprobado al ejecutar el `.ktr` el 13/11/2026. |

## Gráficos de atípicos (T6)

Hechos con `scripts/grafico_caja.py`, que usa los mismos límites que `T6-limites` (−3,44 y 43,66). Ningún valor cruza las líneas rojas.

![Pobreza de los autónomos jóvenes por país, caja](bloque-2_pobreza_autonomos_caja.png)

![Pobreza de los autónomos jóvenes por año](bloque-2_pobreza_autonomos_lineas.png)

## Tiempo y Perfil

Son dos tablas pequeñas que comparten todos los bloques. Se hacen a mano con Data grid (`Dimension Tiempo` y `Dimension Perfil`), porque no salen de ningún fichero.

- `tiempo.csv`: cada año de 2015 a 2025 con su periodo: `antes_covid` (2015-2019), `covid` (2020-2021) y `despues_covid` (2022-2025).
- `perfil.csv`: las 9 combinaciones de sexo (hombre, mujer, total) y grupo de edad (joven 20-29, adulto 30-64, todos 18-64), con la edad mínima y la máxima. La columna `nota_edad` avisa en las filas de `todos` de que no todas las fuentes usan la misma edad. El GEM e `ilc_iw01` usan 18-64, y `lfsa_egaps` (bloque 3) usa 20-64 porque no tiene el tramo 18-64.

## Problemas que me encontré y cómo los resolví

| Problema | Por qué pasaba | Cómo lo resolví |
|---|---|---|
| Al leer el CSV, los textos salían cortados (`mujer` salía como `m`) | Al darle a *Get Fields*, Pentaho pone a cada campo un *Length* según las primeras filas | En `Leer ilc_iw01` dejé vacío el *Length* de todos los campos |
| En `T6-limites` los límites salían mucho más grandes de lo normal | Con el Mac en español, Pentaho lee la constante `1.5` como 15 | Calculo el margen como 3 × RIC ÷ 2, que da lo mismo y no lleva decimales |
| El `.ktr` leía `ilc_iw01.csv` con la ruta de mi ordenador, así que en el de los demás no lo encontraría | Al elegir el fichero con *Browse*, Spoon guarda la ruta completa | La cambié a `${Internal.Entry.Current.Directory}/../datos/originales/eurostat/ilc_iw01.csv`, como en los otros `.ktr`. Al ejecutarlo otra vez, `pobreza.csv` sale exactamente igual |

## Cómo comprobarlo

Desde la raíz del repositorio, `python3 scripts/validar_ktr.py f1_limpiar_pobreza.ktr` ejecuta el `.ktr` y da TODO CUADRA (con la versión del script que arregló Rares para los pasos que reciben 0 filas, como `T7 fuera de rango`). Las salidas siguen el orden de columnas de C11 y van ordenadas por país, año, sexo, grupo de edad e indicador (C14).

## Decisiones del bloque

Se pasan a `DECISIONES.md` al juntar los bloques.

| Fecha | Decisión | Por qué | Quién |
|---|---|---|---|
| 10/11/2026 | `bu` también cuenta como no fiable | Lleva la `u`, igual que `u` | Nikolas |
| 10/11/2026 | La bajada de España en 2025 no es un atípico | Está dentro de los límites de la caja | Nikolas |
| 10/11/2026 | En `pobreza.csv` no hay grupo adulto | `ilc_iw01` no tiene el tramo 30-64. En `perfil.csv` sí está, porque lo usan otros bloques | Nikolas |
| 10/11/2026 | `tiempo.csv` y `perfil.csv` se hacen con Data grid | Son tablas pequeñas y fijas | Nikolas |
| 10/11/2026 | En `T6-limites` el margen se calcula como 3 × RIC ÷ 2 | Con el Mac en español, Pentaho lee la constante `1.5` como 15. El resultado es el mismo | Nikolas |
| 13/11/2026 | El `.ktr` lee y escribe con `${Internal.Entry.Current.Directory}` | Así funciona en el ordenador de cualquiera del grupo | Nikolas |
| 13/11/2026 | Los límites de la T6 se calculan solo con `sexo = total` | Es la regla común de los cuatro bloques. Si se mezclan los tres sexos, la caja junta tres poblaciones distintas, y las diferencias reales entre hombres y mujeres pueden parecer atípicos. `total` es además el dato que se compara entre países. El resultado no cambia, 0 atípicos | Grupo (propuesto por Rares) |
| 13/11/2026 | `perfil.csv` lleva la columna `nota_edad` en las filas de `todos` | Perfil es una dimensión común a todas las medidas. Si una fuente usa otra edad, la dimensión tiene que decirlo y no esconderlo | Grupo (propuesto por Rares) |

## Capturas

Del bloque ejecutado en Spoon el 27/11/2026, con el `.ktr` tal como está en `main`.

**El `.ktr` entero en Spoon, con todos los pasos acabados sin error**

![El .ktr entero en Spoon](bloque-2/b2_01_lienzo.png)

**Filas de cada paso: 47.304 leídas, 1.452 al final, 0 errores y 0 filas en `T7 fuera de rango`**

![Step Metrics](bloque-2/b2_02_step_metrics.png)

**`ilc_iw01` tal cual viene, con países de fuera de la lista, huecos y bandera `u` (T1, T2)**

![ilc_iw01 en bruto](bloque-2/b2_03_preview_leer_ilc_iw01.png)

**Después de la T1 y la T2: códigos del grupo (`GR`, `mujer`), indicador y columna `fiable`**

![Datos tras T2-fiable](bloque-2/b2_04_preview_t2_fiable.png)

**Límites de la T6: −3,44 y 43,66**

![Límites de la T6](bloque-2/b2_05_preview_t6_limites.png)

**La dimensión Perfil, con sus 9 combinaciones de sexo y grupo de edad**

![Dimension Perfil](bloque-2/b2_06_preview_dimension_perfil.png)
