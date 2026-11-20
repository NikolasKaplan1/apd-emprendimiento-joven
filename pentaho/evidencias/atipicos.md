# Atípicos con varias variables · Isolation Forest, LOF y DBSCAN

**Quién lo hace.** Germán, del 19/11 al 20/11/2026, en la rama `atipicos`. Revisado en grupo el 20/11.
**Parte de.** Apartado 4, puntos 7 y 8 de la guía del grupo. Completa la T6 de los cuatro bloques.
**Script.** [`scripts/atipicos_varias_variables.py`](../../scripts/atipicos_varias_variables.py). Todas las salidas están en [`atipicos/`](atipicos/).

## 1. Por qué se hace

La T6 de cada bloque busca atípicos con la regla de 1,5 × RIC, que mira **una variable cada vez**, y con ella ningún bloque tiene atípicos. Un país-año puede ser normal en cada medida por separado y raro en la combinación (por ejemplo, mucha gente emprendiendo y a la vez muy poca pobreza entre los autónomos). Para eso están los algoritmos del Tema 6 (D11, D16-D19), que miran **varias variables a la vez**.

La profesora lo dejó como **opcional** el 13/11 («con lo que habéis hecho ya cumplís»). Se hace en Python porque Pentaho no tiene estos algoritmos.

## 2. Datos

Tabla `datos/unificado/emprendimiento.csv`, la salida de `f2_unificar` (1.089 filas).

| Elección | Valor | Por qué |
|---|---|---|
| Unidad | Una fila por país y año | Es la pregunta del trabajo, comparar países a lo largo del tiempo |
| Perfil | `sexo = total`, `grupo_edad = joven` | El trabajo va de emprender siendo joven, y con `total` no se mezclan hombres y mujeres |
| Años | 2015-2022 | `tea_calculada` sale de la encuesta del GEM por persona, que acaba en 2022 |
| Variables | `tea_calculada`, `tasa_autoempleo`, `pobreza_autonomos` | Una de cada fuente (GEM, `lfsa_egaps` y `ilc_iw01`). Cuentan si se emprende, si se trabaja por cuenta propia y si eso da para vivir |
| Escalado | Z-score (`StandardScaler`) | Las tres van en escalas distintas, y sin escalar pesaría más la que tiene números más grandes. Además, `eps` de DBSCAN solo tiene sentido con las variables en la misma escala |

**Huecos.** Los tres algoritmos no admiten vacíos. De las 88 filas (11 territorios × 8 años) se quitan las 18 con algún vacío, y **no se rellenan**, que es la regla de todo el trabajo.

| Territorio | Filas fuera | Motivo |
|---|---|---|
| EU27 | 8 | No tiene `tea_calculada` (es un agregado de Eurostat, no un país del GEM) |
| LU | 7 | Sin edad en el GEM desde 2018 y sin pobreza de autónomos jóvenes |
| DE | 2 | Falta la TEA o la pobreza de esos años |
| SE | 1 | Falta un dato |

Quedan **70 filas de 10 países**.

**Datos poco fiables.** En 19 de las 70 filas la pobreza de autónomos lleva la bandera `u` de Eurostat (`pobreza_autonomos_fiable = no`). Son todos los años de Croacia y Suecia, tres de Alemania y uno de Luxemburgo. Se dejan dentro, porque quitarlas deja 51 filas y dos países enteros fuera, pero cada marca se mira con su bandera (sección 6).

## 3. Parámetros · se parte de los de clase

| Método | De clase (Tema 6) | Usado | Por qué |
|---|---|---|---|
| Isolation Forest | `contamination=0.05`, `random_state=42` | Los mismos (`n_estimators=100`, el valor por defecto) | Sin motivo para cambiarlos |
| LOF | `n_neighbors=20`, `contamination=0.05` | Los mismos | Sin motivo para cambiarlos (ver la sensibilidad) |
| DBSCAN | `eps=0.5`, `min_samples=5` | `eps=1.15`, `min_samples=5` | Con `eps=0.5` salen como ruido **65 de 70 filas** (93 %). En clase se usó con un conjunto mucho más grande, el del Titanic. Con 70 filas en tres dimensiones los puntos están más separados y hace falta un radio mayor |

**Cómo se eligió `eps`.** Con el gráfico k-distancia (distancia de cada punto a su 5.º vecino, ordenada). La distancia más pequeña ya es 0,49, así que con `eps=0.5` casi ningún punto tiene 5 vecinos tan cerca. El codo de la curva está hacia 1,1-1,2. Se eligió 1,15 porque marca una proporción parecida a la de los otros dos métodos (5 filas, el 7 %).

![Gráfico k-distancia](atipicos/atipicos_dbscan_kdistancia.png)

### Sensibilidad · ¿cambia el resultado con los parámetros?

Con tan pocas filas, LOF y DBSCAN cambian según `k` y `eps`. El script prueba varios valores y lo guarda en [`sensibilidad_parametros.csv`](atipicos/sensibilidad_parametros.csv).

| Método | Parámetro | Marcadas |
|---|---|---|
| LOF | `n_neighbors=5` | DE 2015, PL 2015, PL 2022, SE 2022 |
| LOF | `n_neighbors=10` | PL 2015, PL 2016, PL 2022, SK 2020 |
| LOF | `n_neighbors=15` | DE 2015, PL 2016, SE 2017, SK 2020 |
| LOF | **`n_neighbors=20`** (clase) | **DE 2015, PL 2016, PL 2022, SK 2020** |
| DBSCAN | `eps=0.5` (clase) | 65 filas |
| DBSCAN | `eps=0.75` | 42 filas |
| DBSCAN | `eps=1.0` | 12 filas |
| DBSCAN | `eps=1.1` | 7 filas |
| DBSCAN | **`eps=1.15`** | **GR 2020, PL 2015, PL 2022, SK 2016, SK 2017** |
| DBSCAN | `eps=1.2` | PL 2015 |
| DBSCAN | `eps=1.4` | ninguna |

**Lo que se saca.** Las marcas de un solo método dependen del ajuste. **PL 2022, PL 2016 y SK 2020** salen con casi cualquier `k` de LOF y además con Isolation Forest, así que son las estables. Por eso solo se dan por firmes las que marcan dos o tres métodos.

## 4. Resultados

![Atípicos por consenso](atipicos/atipicos_dispersion_consenso.png)

| Observación | TEA calc. | Autoempleo | Pobreza autón. | IF | LOF | DBSCAN | Métodos | Encuestados | Pobreza fiable |
|---|---|---|---|---|---|---|---|---|---|
| PL 2022 | 2,37 | 10,69 | 40,9 | sí | sí | sí | **3** | 1.579 | sí |
| SK 2020 | 21,72 | 11,94 | 6,5 | sí | sí | no | **2** | 374 | sí |
| PL 2016 | 19,57 | 9,07 | 30,6 | sí | sí | no | **2** | 327 | sí |
| SK 2019 | 19,91 | 10,64 | 3,5 | sí | no | no | 1 | 284 | sí |
| PL 2015 | 12,59 | 8,92 | 38,1 | no | no | sí | 1 | 338 | sí |
| DE 2015 | 5,97 | 3,11 | 37,7 | no | sí | no | 1 | 622 | **no** |
| SK 2017 | 5,03 | 10,43 | 8,4 | no | no | sí | 1 | 398 | sí |
| SK 2016 | 3,35 | 10,88 | 12,8 | no | no | sí | 1 | 418 | sí |
| GR 2020 | 13,09 | 12,83 | 25,4 | no | no | sí | 1 | 462 | sí |

**Lectura.**
- **Los atípicos no son puntos sueltos, son países.** Polonia y Eslovaquia tienen 7 de las 9 marcas.
- **Polonia 2022** es la única que marcan los tres. La pobreza de los autónomos jóvenes salta de 26,0 en 2021 a 40,9, y además su TEA está entre 2 y 3,5 desde 2020, cuando en 2016 era 19,6. La muestra es grande (1.579 encuestados), así que no es ruido.
- **Polonia 2015 y 2016** tienen unos 330 encuestados, y desde 2017 pasan a más de 1.100. Con una muestra tan pequeña la TEA es poco precisa.
- **Eslovaquia 2018-2020** tiene una TEA muy alta (19,4, 19,9 y 21,7) con una pobreza muy baja (6,5, 3,5 y 6,5) y muestras pequeñas (284-374). 2016 y 2017 son lo contrario, con una TEA baja. Es una serie que sube y baja mucho.
- **Grecia 2020** es un pico de un solo año (8,9 en 2019, 13,1 en 2020 y 7,2 en 2021).
- **Alemania 2015** solo sale con el LOF de clase, y su pobreza de autónomos (37,7, frente a 20,2 al año siguiente) es justo un dato que Eurostat marca como poco fiable.

| Gráfico | Qué muestra |
|---|---|
| [`atipicos_pca_metodos.png`](atipicos/atipicos_pca_metodos.png) | Las 70 filas proyectadas en 2D (PCA), un panel por método |
| [`atipicos_puntuaciones.png`](atipicos/atipicos_puntuaciones.png) | Las 15 filas con más puntuación en Isolation Forest y en LOF |
| [`atipicos_mapa_pais_anio.png`](atipicos/atipicos_mapa_pais_anio.png) | País × año con cuántos métodos marcan cada fila |

![Mapa país × año](atipicos/atipicos_mapa_pais_anio.png)

## 5. Tabla de atípicos por tipo

Los tipos son los de clase (Tema 6, D8). Ningún dato del hecho se borra ni se corrige por este análisis, igual que en la T6.

| Observación | Métodos | Tipo (D8) | Qué se miró | Decisión |
|---|---|---|---|---|
| PL 2022 | 3 | **Extraordinario sin explicación** | Muestra grande y dato fiable. No es error. La inflación de 2022 podría explicar la subida de la pobreza, pero es una hipótesis sin fuente | Se mantiene. Lo que se concluya de la pobreza de autónomos se comprueba **con y sin** PL 2022, como pide clase para este tipo |
| SK 2019, SK 2020 | 1 y 2 | **Grupo con un patrón distinto** | Eslovaquia 2018-2020, TEA alta con pobreza baja. Cada valor por separado está dentro de los límites de la T6 | Se mantienen. Se analiza Eslovaquia como grupo y se avisa de que sus muestras son pequeñas |
| SK 2016, SK 2017 | 1 (solo DBSCAN) | **Grupo con un patrón distinto** | La misma serie de Eslovaquia, ahora con TEA baja. Desaparecen con `eps=1.2` | Se mantienen. Van con el grupo de Eslovaquia |
| PL 2015, PL 2016 | 1 y 2 | **Extraordinario sin explicación** | Unos 330 encuestados, frente a más de 1.100 desde 2017. Germán lo planteó como posible error por la muestra, pero un error no se puede demostrar con estos datos | Se mantienen. Se avisa de la muestra pequeña y se comprueba con y sin estos dos años |
| DE 2015 | 1 (solo LOF) | **Error** (dato poco fiable de la fuente) | Su pobreza de autónomos lleva la bandera `u` de Eurostat y casi duplica la del año siguiente | Ya está marcado con `pobreza_autonomos_fiable = no` en el hecho. No se usa para sacar conclusiones |
| GR 2020 | 1 (solo DBSCAN) | **Acontecimiento extraordinario real** | Pico de un año que vuelve a su nivel en 2021. Coincide con 2020, pero que sea por la covid es una hipótesis sin fuente | Se mantiene, porque es relevante para la pregunta del trabajo |

> Las causas externas (inflación, covid) son **hipótesis**. Para escribirlas como hecho en la memoria hace falta una fuente que las respalde.

## 6. Limitaciones

- **Pocas filas.** 70 filas y 3 variables. Por eso solo se dan por firmes las marcas de dos o tres métodos.
- **DBSCAN necesita un `eps` distinto del de clase.** Está justificado con la k-distancia y con la sensibilidad, pero es una elección nuestra.
- **Faltan EU27 y Luxemburgo** por falta de datos.
- **Muestras pequeñas** en el GEM por persona (PL 2015-2016, SK 2016-2020). Parte de lo que se marca puede ser ruido de la muestra.
- **19 filas con pobreza poco fiable.** Solo una sale marcada (DE 2015), y su caso se trata como error de la fuente.

## 7. Reproducir

Desde la raíz del repositorio (necesita pandas, numpy, matplotlib y scikit-learn).

```bash
python3 scripts/atipicos_varias_variables.py
```

Escribe en `pentaho/evidencias/atipicos/` los cinco gráficos, `atipicos_varias_variables.csv` (las 70 filas con las puntuaciones y marcas de cada método), `atipicos_marcados.csv` (las 9 marcadas) y `sensibilidad_parametros.csv`. Con la semilla 42 el resultado es siempre el mismo.

## 8. Decisiones

| Fecha | Decisión | Alternativas | Por qué | Quién |
|---|---|---|---|---|
| 19/11/2026 | Una fila por país y año de los jóvenes (`sexo = total`), 2015-2022, con TEA calculada, tasa de autoempleo y pobreza de autónomos escaladas con Z-score | Analizar a las personas del bloque 1 | Responde a la pregunta del trabajo y usa una medida de cada fuente | Germán |
| 19/11/2026 | Las filas con algún vacío se quitan y no se rellenan (quedan 70 de 88) | Rellenar con la media | Es la regla de todo el trabajo. Un valor inventado podría crear o tapar un atípico | Germán |
| 19/11/2026 | DBSCAN con `eps=1.15` en vez del 0,5 de clase, elegido con el gráfico k-distancia | `eps=0.5` | Con 0,5 sale como ruido el 93 % de las filas | Germán |
| 20/11/2026 | LOF con el `n_neighbors=20` de clase en vez de 10 | `n_neighbors=10` | 10 no tenía un motivo escrito y 20 es el de clase. El núcleo (PL 2022, PL 2016 y SK 2020) no cambia, PL 2015 pasa de dos métodos a uno y aparece DE 2015 | Grupo |
| 20/11/2026 | Solo se dan por firmes las marcas de dos o tres métodos, y el script guarda la sensibilidad a los parámetros | Dar por buena cualquier marca | Con 70 filas, las marcas de un solo método cambian con el ajuste | Grupo |
| 20/11/2026 | Cada marca se clasifica con los cuatro tipos de clase (D8) y ningún dato del hecho se borra ni se corrige | Quitar los atípicos | Es lo que pide clase. Primero se investiga el origen y después se decide | Germán, revisado en grupo |
| 20/11/2026 | Script en `scripts/` y salidas en `pentaho/evidencias/atipicos/`, que el script encuentra desde la raíz del repositorio | Carpeta `atipicos/` en la raíz | Es el orden del repositorio desde el 06/11, y el script funciona desde cualquier carpeta | Grupo |
