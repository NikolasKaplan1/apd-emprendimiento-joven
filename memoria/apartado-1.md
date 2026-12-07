# Apartado 1 · Definir el proyecto centrado en los datos

Este apartado cuenta de qué va el proyecto, qué problema queremos resolver, para quién, qué objetivos nos ponemos y cómo vamos a saber si los hemos cumplido. Sigue las seis tareas del enunciado en su orden. Todo lo que aparece aquí está escrito sobre lo que el almacén tiene de verdad, sin prometer datos que no hemos conseguido.

## 1. Temática

**Emprendimiento y empleo joven**, dentro del ámbito de la economía y la sociedad.

La elegimos el 16/10 frente a otra idea, la economía circular, por tres motivos.

- **Nos toca de cerca.** Somos estudiantes que dentro de poco vamos a tener que decidir si trabajar para otros o montar algo propio.
- **Hay muchas fuentes abiertas** que hablan del tema desde ángulos distintos. El GEM mide cuánta gente emprende y Eurostat cuántos autónomos hay y qué riesgo de pobreza tienen. Así el proyecto obliga a integrar fuentes, que es de lo que trata la asignatura.
- **Se puede formular como preguntas que se responden con datos**, que es la prueba de que un problema está bien acotado (Tema 4).

## 2. El problema

> **¿Cómo es emprender joven en España frente a otros países de la UE, qué riesgos tiene y para quién?**

Hoy un joven que duda entre ser autónomo o asalariado no tiene dónde mirarlo. Los datos existen, pero están repartidos entre organismos distintos, en formatos distintos (SPSS, CSV de Eurostat, indicadores publicados en la web del GEM), con tramos de edad distintos y sin una vista que los junte. Sin juntarlos no se puede contestar a lo básico: si en España se emprende mucho o poco, qué riesgo de pobreza tiene ser autónomo joven frente a asalariado, y si hombres y mujeres lo viven igual.

El problema general lo bajamos a cuatro preguntas que forman la **v1** del proyecto, la que tiene que funcionar sí o sí.

| # | Pregunta | Qué datos la responden | Años |
|---|---|---|---|
| P1 | ¿Se emprende más o menos en España que en otros países de la UE? | TEA del GEM, calculada por nosotros desde cada persona encuestada y la publicada por país | 2015-2025 |
| P3 | ¿Qué diferencia de riesgo de pobreza hay entre un joven autónomo y uno asalariado? | Riesgo de pobreza de autónomos frente a asalariados (Eurostat `ilc_iw01`) | 2015-2025 |
| P4 | ¿Cuánto autoempleo joven hay y dónde? | Autónomos y ocupados (Eurostat `yth_empl_040` y `lfsa_egaps`) y la tasa de autoempleo que sacamos de ellos | 2015-2025 |
| P5 | ¿Emprenden más los hombres o las mujeres? | Las mismas medidas, separadas por sexo | 2015-2025 |

**Qué es «joven».** En todo el proyecto, joven es de 20 a 29 años. Es el único tramo que comparten las tres fuentes. En `docs/diccionario_medidas.md` está qué edad real hay detrás de cada grupo en cada fuente.

**Qué dejamos fuera y por qué.** Las preguntas P2 (supervivencia de empresas), P6 (sectores), P7 (estudios) y P8 (financiación y formación) pasan a una v2 o v3. P6 solo tiene datos del GEM de 2020, y P2 cuenta empresas, no personas, así que no encaja en un hecho donde una fila es un perfil de persona. Además, P1 compara España con 9 países y no con la media de la UE, porque el GEM no publica una media europea y la de nuestros 9 países no la representa (faltan 18). P4 se responde por países y no por comunidades autónomas, porque las fuentes con comunidades solo traen España y no se pueden comparar con Europa. Las tres decisiones están en `DECISIONES.md`.

## 3. Lienzo del problema (4W)

| W | Respuesta |
|---|---|
| **Who** · las partes interesadas | **Quien usa el resultado.** Jóvenes de 20 a 29 años, estudiantes y recién titulados que dudan entre emprender o trabajar por cuenta ajena. **Quien orienta.** Los servicios de emprendimiento y empleo de las universidades, que asesoran a esos jóvenes. **Quien decide.** Las administraciones que diseñan las ayudas al emprendimiento joven y al autoempleo, en España y en la UE. **Quien reutiliza los datos.** Periodistas e investigadores que estudian el mercado laboral joven. **Quien se ve afectado.** Los propios jóvenes autónomos, que son los que corren el riesgo si la decisión sale mal |
| **What** · el problema y su naturaleza | Es un problema de **falta de información integrada y comparable**. Los datos están, pero dispersos en varias fuentes, con distinta granularidad (persona o país), distintos tramos de edad y distintos años. Por eso la decisión de emprender se toma por intuición. Debajo hay una pregunta de **desigualdad**: si emprender siendo joven en España es más arriesgado que en otros países, y si lo es más para las mujeres |
| **Where** · situación, momento y contexto | **Dónde.** España comparada con 9 países de la UE (Alemania, Croacia, Eslovaquia, Eslovenia, Grecia, Luxemburgo, Países Bajos, Polonia y Suecia) y con el conjunto de la UE-27 cuando Eurostat lo publica. **Cuándo.** De 2015 a 2025, con la crisis de la COVID en medio. La encuesta del GEM por persona llega hasta 2022, porque se publica con tres años de retraso, y el resto hasta 2025. **Contexto.** El paro juvenil en España es de los más altos de la UE, y el autoempleo aparece a menudo como salida. Los 9 países son los de la UE que tienen la encuesta del GEM por persona los 8 años de 2015 a 2022 |
| **Why** · beneficio e impacto | **Para el joven**, decidir con datos de su edad y su sexo, y no por lo que se oye. **Para universidades y administraciones**, ver dónde está España frente a otros países y si las ayudas deberían ir a los perfiles con más riesgo. **Para la sociedad**, evitar que se empuje a los jóvenes a un autoempleo que acaba en pobreza, y dejar unos datos abiertos, limpios y reutilizables (como tripletas schema.org en el Apartado 5) que hoy no existen juntos |

## 4. Objetivos

**Objetivo general.** Medir cuánto emprenden los jóvenes en España frente a otros países de la UE entre 2015 y 2025, qué riesgo de pobreza tiene ser autónomo y cómo cambia según el sexo, integrando fuentes abiertas en un almacén de datos.

| # | Objetivo específico | Pregunta |
|---|---|---|
| O1 | **Integrar** el GEM (por persona y por país), tres tablas de Eurostat y Wikidata en un almacén de datos en MySQL, con un proceso de Pentaho que se pueda repetir | Todas |
| O2 | **Comparar** cuánto se emprende en España con los otros 9 países, año a año | P1 |
| O3 | **Cuantificar** la diferencia de riesgo de pobreza entre autónomos y asalariados jóvenes, en España y en la UE-27 | P3 |
| O4 | **Medir** el peso del autoempleo joven en cada país y su evolución | P4 |
| O5 | **Comparar** a hombres y mujeres en emprendimiento, autoempleo y riesgo de pobreza | P5 |
| O6 | **Visualizar** las respuestas a las cuatro preguntas en dos visualizaciones y publicar parte de los datos como tripletas schema.org | Todas |

## 5. Casos de uso

Cada caso de uso dice quién usa el resultado, qué consulta y qué decide con él.

| # | Caso de uso | Quién (Who) | Objetivos |
|---|---|---|---|
| CU1 | **Como** joven de 20 a 29 años que duda entre hacerse autónomo o buscar trabajo, **quiero** ver el riesgo de pobreza de los autónomos de mi edad frente al de los asalariados, en España y en la UE-27, **para** saber qué riesgo asumo si me hago autónomo | Joven | O3 |
| CU2 | **Como** orientador del servicio de emprendimiento de una universidad, **quiero** comparar cuánto se emprende en España con otros países de la UE y cómo ha cambiado desde 2015, **para** explicar a los estudiantes en qué contexto emprenderían | Universidad | O2 |
| CU3 | **Como** técnico de una administración de empleo, **quiero** ver en un mapa de Europa la tasa de autoempleo joven de cada país, **para** saber si España está por encima o por debajo y si hacen falta más ayudas | Administración | O4, O6 |
| CU4 | **Como** responsable de políticas de igualdad, **quiero** comparar a mujeres y hombres jóvenes en emprendimiento y en riesgo de pobreza siendo autónomos, **para** decidir si las ayudas deben tener en cuenta el sexo | Administración | O5 |
| CU5 | **Como** periodista o investigador, **quiero** consultar los datos ya limpios y enlazados con Wikidata, **para** reutilizarlos sin repetir la limpieza | Reutilizador | O1, O6 |

## 6. Métricas clave

Hay dos tipos de métricas (Tema 4). Las **del objetivo** dicen si hemos respondido a las preguntas. Las **de los datos** dicen si podemos fiarnos de la respuesta, y se comprueban en el Apartado 4.

### 6.1 Métricas del objetivo

| Métrica | Cómo se calcula | Se cumple si | Objetivo |
|---|---|---|---|
| Fuentes integradas | Número de fuentes cargadas en el almacén desde un único job de Pentaho | Las 5 fuentes y Wikidata, cargadas con un clic | O1 |
| Puesto de España en TEA | Posición de España entre los 10 países, ordenados por TEA, en cada año | Hay puesto para cada año de 2015 a 2025 | O2 |
| Diferencia de TEA con cada país | TEA de España − TEA del país, en puntos | Se puede calcular con los 9 países | O2 |
| Brecha de pobreza del autónomo joven | Riesgo de pobreza de autónomos de 20-29 − el de asalariados de 20-29, en puntos | Se calcula para España y la UE-27 en todos los años con dato publicado | O3 |
| Tasa de autoempleo joven | Autónomos de 20-29 ÷ ocupados de 20-29 × 100 | Existe para los 10 países y la UE-27 | O4 |
| Brecha por sexo | Valor de las mujeres − valor de los hombres, en TEA, tasa de autoempleo y pobreza | Se calcula para las tres medidas | O5 |
| Preguntas respondidas | Preguntas de la v1 que se contestan con una visualización | 4 de 4, en 2 visualizaciones | O6 |

### 6.2 Métricas de los datos

| Métrica | Cómo se calcula | Qué ha salido | Dónde se ve |
|---|---|---|---|
| Completitud | Celdas con dato de cada medida, sobre las 1.089 filas del hecho. Los huecos se dejan vacíos y se explica su motivo, nunca se rellenan con 0 ni con medias | De 108 (TEA publicada, que solo existe para el total) a 1.089 (ocupados) | `docs/diccionario_medidas.md` |
| Cobertura temporal | Años con dato de cada medida | 2015-2025 en Eurostat y en la TEA publicada, 2015-2022 en la TEA calculada | `docs/diccionario_medidas.md` |
| Validez | La TEA que calculamos desde cada persona coincide con la que publica el GEM para el mismo país y año, con menos de una décima de diferencia | 67 de 75 casos. Siete de los ocho que se salen se explican por las personas sin edad | `pentaho/evidencias/bloque-1.md` y `f2.md` |
| Consistencia | Autónomos y ocupados jóvenes + adultos = los de 20 a 64, en cada país, año y sexo | 348 de 363 cuadran, 15 sin dato de autónomos y 0 que no cuadren | `pentaho/evidencias/bloque-3.md` |
| Fiabilidad | Valores de Eurostat que llevan la marca de poco fiables (columnas `_fiable`) | Se cuentan, se marcan con `no` y no se borran | `pentaho/evidencias/bloque-2.md` y `bloque-3.md` |
| Reproducibilidad | Lanzar el job dos veces seguidas da las mismas filas, sin duplicar | Las dos veces terminan con código 0 y las mismas filas | `pentaho/evidencias/job.md` |

## 7. Cómo lo consensuamos con el profesorado

El enunciado pide que este apartado se acuerde en las prácticas. Estos fueron los pasos.

| Fecha | Con quién | Qué se acordó |
|---|---|---|
| 16/10 | Profesor | Le valió el tema. Pidió explorar todas las columnas antes de cerrar el diseño, quitar lo que no tuviera datos y mantener el sexo como pregunta (P5) |
| 23/10 | Profesora | Un solo hecho, EMPRENDIMIENTO, con la persona como dimensión, empezando por una versión sencilla y ampliando si hay datos. De ahí salen la v1 y las versiones siguientes |
| 30/10 | Profesora | Hay que integrar los datos por persona y por país. Si no hay datos recientes de una fuente, se reduce el análisis a los años con datos en lugar de inventarlos |
