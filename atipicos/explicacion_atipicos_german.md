# Atípicos con varias variables (puntos 7 y 8) · Germán

Documento que explica todo lo que se ha hecho: qué pedía la guía, qué datos se han usado, qué hace el script, qué resultados salen, cómo leer los gráficos y qué queda por revisar.

---

## 1. Qué había que hacer

Según la guía, mi parte (puntos 7 y 8) era:

1. Un script `scripts/atipicos_varias_variables.py` con **Isolation Forest, LOF y DBSCAN**.
2. Aplicarlo a **una fila por país y año**, con `tea_calculada`, `tasa_autoempleo` y `pobreza_autonomos` de los **jóvenes (sexo = total)**, **2015-2022**, escaladas con **Z-score**.
3. Los **gráficos** de ese análisis.
4. La **tabla de atípicos por tipo** para la memoria: error, hecho real extraordinario, extraordinario sin explicación, grupo que se comporta distinto.

Quedan fuera de este documento el borrador de media página y la decisión de la licencia.

---

## 2. Datos de partida

Archivo: `datos/unificado/emprendimiento.csv`.

- 1.089 filas y 16 columnas.
- 11 geografías: DE, ES, EU27, GR, HR, LU, NL, PL, SE, SI, SK (EU27 es un agregado, no un país).
- Años 2015-2025.
- `sexo` toma los valores `hombre`, `mujer`, `total`; `grupo_edad` toma `adulto`, `joven`, `todos`.

### Filtro aplicado

`sexo == "total"`, `grupo_edad == "joven"`, `2015 <= anio <= 2022`.

Esto deja **88 filas** (11 geografías × 8 años).

### Valores vacíos

Los tres algoritmos no admiten NaN, así que se eliminan las filas con algún vacío en las tres variables. Se excluyen **18 de 88**:

| Geografía | Filas excluidas | Motivo |
|---|---|---|
| EU27 | 8 | No tiene `tea_calculada` (además es un agregado) |
| LU | 7 | Casi no tiene `tea_calculada` ni `pobreza_autonomos` |
| DE | 2 | Faltan datos de pobreza o TEA |
| SE | 1 | Falta algún dato |

Quedan **70 filas y 10 países**.

---

## 3. Qué hace el script paso a paso

Archivo: `scripts/atipicos_varias_variables.py`. Se ejecuta desde la raíz del proyecto:

```bash
python scripts/atipicos_varias_variables.py
```

Requiere `pandas`, `numpy`, `matplotlib` y `scikit-learn`.

1. **Parámetros** al principio del archivo (ver sección 4). Es lo único que hay que tocar si los de clase son distintos.
2. **Carga y filtrado** del CSV, y eliminación de filas con vacíos.
3. **Escalado Z-score** con `StandardScaler`: cada variable queda con media 0 y desviación 1, para que ninguna pese más solo por estar en otra escala.
4. **Isolation Forest:** aísla observaciones con cortes aleatorios; las que se aíslan en pocos cortes son atípicas.
5. **LOF (Local Outlier Factor):** compara la densidad local de cada punto con la de sus vecinos; un valor mayor que 1 indica que está en una zona menos densa que su entorno.
6. **DBSCAN:** agrupa por densidad; los puntos que no encajan en ningún grupo se etiquetan como ruido (`-1`) y se consideran atípicos.
7. **Consenso:** se cuenta cuántos de los tres métodos marcan cada fila (`n_metodos`, de 0 a 3).
8. **Salidas:** guarda gráficos y tablas.

---

## 4. Parámetros usados

Yo no conocía los parámetros de clase, así que he puesto valores razonables. **Si los de clase son otros, cámbialos en el bloque `PARÁMETROS` y vuelve a ejecutar.**

| Método | Parámetros | Comentario |
|---|---|---|
| Isolation Forest | `n_estimators=100`, `contamination=0.05`, `random_state=42` | Marca el 5 % más anómalo (4 filas) |
| LOF | `n_neighbors=10`, `contamination=0.05` | Marca el 5 % con mayor LOF (4 filas) |
| DBSCAN | `eps=1.15`, `min_samples=5` | `eps` elegido con el gráfico k-distancia |

### Por qué eps = 1,15

DBSCAN es muy sensible a `eps`. Probé varios valores:

| eps | Filas marcadas como ruido |
|---|---|
| 1,0 | 12 (demasiadas, el 17 % de la muestra) |
| 1,05 | 12 |
| 1,1 | 7 |
| **1,15** | **5** |
| 1,2 | 1 |
| ≥ 1,4 | 0 |

Elegí 1,15 porque marca una proporción parecida a la de los otros dos métodos y está justo donde la curva k-distancia empieza a subir.

---

## 5. Resultados

### Cuántas filas marca cada método

- Isolation Forest: 4
- LOF: 4
- DBSCAN: 5 (y encuentra un solo cluster grande)

### Observaciones marcadas

| Observación | TEA calc. | Autoempleo | Pobreza autón. | IF | LOF | DBSCAN | Nº métodos |
|---|---|---|---|---|---|---|---|
| PL 2022 | 2,37 | 10,69 | 40,9 | sí | sí | sí | **3** |
| SK 2020 | 21,72 | 11,94 | 6,5 | sí | sí | no | 2 |
| PL 2016 | 19,57 | 9,07 | 30,6 | sí | sí | no | 2 |
| PL 2015 | 12,59 | 8,92 | 38,1 | no | sí | sí | 2 |
| SK 2019 | 19,91 | 10,64 | 3,5 | sí | no | no | 1 |
| SK 2017 | 5,03 | 10,43 | 8,4 | no | no | sí | 1 |
| SK 2016 | 3,35 | 10,88 | 12,8 | no | no | sí | 1 |
| GR 2020 | 13,09 | 12,83 | 25,4 | no | no | sí | 1 |

### Lectura general

- **Una sola observación la marcan los tres métodos:** PL 2022.
- **Polonia y Eslovaquia concentran 7 de las 8 marcas.** El mensaje principal es que los atípicos no son puntos sueltos, son países.
- **Polonia 2015-2016:** la muestra pasa de unos 330 encuestados a 1.177 en 2017 (y ~1.650 después). La TEA de esos dos años parece ruido de muestra pequeña.
- **Eslovaquia 2018-2020:** TEA alta (19,4 / 19,9 / 21,7) con pobreza muy baja (6,5 / 3,5 / 6,5), con muestras pequeñas (284-374).
- **Grecia 2020:** pico de TEA de un solo año (8,9 en 2019, 13,1 en 2020, 7,2 en 2021).

---

## 6. Tabla de atípicos por tipo (para la memoria)

Es el entregable que más valora la profesora. Está completa en `resultados/tabla_atipicos_por_tipo.md`. Resumen:

| Observación | Tipo propuesto | Idea clave |
|---|---|---|
| PL 2022 | Extraordinario sin explicación | Pobreza 26,0 → 40,9 con muestra grande (1.579). Hipótesis: inflación de 2022 |
| SK 2020 | Grupo que se comporta distinto (Eslovaquia) | Patrón de 2018-2020: TEA alta y pobreza baja |
| SK 2019 | Grupo que se comporta distinto (Eslovaquia) | Mismo patrón |
| PL 2016 | Posible error / cambio de muestra | Solo 327 encuestados |
| PL 2015 | Posible error / cambio de muestra | Solo 338 encuestados |
| SK 2017 | Extraordinario sin explicación (débil) | Solo lo marca DBSCAN |
| SK 2016 | Extraordinario sin explicación (débil) | Solo lo marca DBSCAN |
| GR 2020 | Hecho real extraordinario (hipótesis: covid) | Pico de un solo año |

### Aviso importante

La clasificación por tipo es una **propuesta basada en los datos del CSV** (tamaño de muestra y evolución de cada país). Las explicaciones externas (inflación, covid, cambios de encuesta) son **hipótesis que hay que comprobar con una fuente** antes de escribirlas como hecho en la memoria. Ningún caso se puede llamar "error" con seguridad solo con estos datos.

---

## 7. Gráficos

Todos los genera el script y se guardan en `graficos/`.

| Archivo | Qué muestra | Para qué sirve en la memoria |
|---|---|---|
| `atipicos_dispersion_consenso.png` | Las tres variables cruzadas de dos en dos; color y forma según cuántos métodos marcan cada punto | Gráfico principal: se ve dónde están los atípicos |
| `atipicos_pca_metodos.png` | Proyección a 2D (PCA) con tres paneles, uno por método | Comparar qué marca cada algoritmo |
| `atipicos_dbscan_kdistancia.png` | Distancia al 5.º vecino ordenada, con la línea de `eps` | Justificar la elección de `eps` |
| `atipicos_puntuaciones.png` | Las 15 observaciones con mayor puntuación de IF y de LOF | Ver el ranking y quién queda cerca del umbral |
| `atipicos_mapa_pais_anio.png` | Mapa de calor país × año con el nº de métodos que marcan | Ver que los atípicos se concentran en PL y SK |

---

## 8. Archivos entregados

```
scripts/atipicos_varias_variables.py        script completo
graficos/atipicos_*.png                     5 gráficos
resultados/atipicos_varias_variables.csv    las 70 filas con puntuaciones y marcas de cada método
resultados/atipicos_para_clasificar.csv     solo las marcadas, con columnas tipo y explicacion vacías
resultados/tabla_atipicos_por_tipo.md       tabla de la memoria
explicacion_atipicos_german.md              este documento
```

---

## 9. Limitaciones

- **Pocos datos:** 70 filas y 3 variables. Con tan pocas observaciones los resultados cambian bastante según los parámetros.
- **Parámetros no verificados:** no son necesariamente los de clase.
- **Filas excluidas:** LU y EU27 no entran en el análisis por falta de datos.
- **Muestras pequeñas:** parte de los "atípicos" (PL 2015-2016, SK 2018-2020) puede ser ruido muestral y no un fenómeno real.
- **Tipos por confirmar:** hay que contrastar las hipótesis con fuentes externas.

---

## 10. Dudas pendientes con el resto del equipo

- **Número de filas:** el CSV tiene 1.089 filas y años 2015-2025, mientras que la guía habla de 1.350 filas para 2015-2022. Hay que confirmar si falta algún país o si es otro bloque.
- **Regla 1,5 × RIC en Pentaho** (sexo = total, T6): es una parte distinta de la mía y no se ha tocado aquí.
- **Parámetros de clase** para Isolation Forest, LOF y DBSCAN.
