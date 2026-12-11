# Emprender siendo joven en España frente a Europa

![Asignatura](https://img.shields.io/badge/UA-Adquisición%20y%20Preparación%20de%20Datos-0b5394)
![Pentaho](https://img.shields.io/badge/ETL-Pentaho%2010.2-f39c12)
![MySQL](https://img.shields.io/badge/Almacén-MySQL%208-4479a1)
![schema.org](https://img.shields.io/badge/RDF-schema.org-a31f34)
[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/NikolasKaplan1/apd-emprendimiento-joven/main?labpath=graficos%2Fvisualizaciones.ipynb)

Trabajo en grupo de **Adquisición y Preparación de Datos** (3.º del Grado en Ingeniería en Inteligencia Artificial, Universidad de Alicante, curso 2026-2027).

> **¿Cómo es emprender joven en España frente a otros países de la UE, qué riesgos tiene y para quién?**

Exploramos nueve fuentes públicas y elegimos tres, el GEM, Eurostat y Wikidata, que integramos en un almacén de datos en MySQL. La limpieza, la transformación y la carga se hacen con Pentaho en un solo job. El almacén compara a España con 9 países de la UE (y con la UE-27 en las medidas de Eurostat) de 2015 a 2025, en 1.089 filas. Después publicamos los datos como 8.368 tripletas de schema.org y respondemos a las preguntas con dos visualizaciones.

Todo se puede reproducir desde cero ([Reproducir el trabajo](#reproducir-el-trabajo)) y da los mismos ficheros que hay en este repositorio.

## Preguntas

La pregunta principal se reparte en cuatro preguntas, cada una con datos detrás. «Cómo es» lo responden P1 y P4, «qué riesgos tiene» la P3 y «para quién» la P5.

| # | Pregunta | Datos |
|---|---|---|
| P1 | ¿Se emprende más o menos en España que en otros países de la UE? | TEA joven calculada con el GEM por persona, de 2015 a 2022. La publicada por país, de 18 a 64 años, sirve para comprobarla |
| P3 | ¿Qué diferencia de riesgo de pobreza hay entre un joven autónomo y uno asalariado? | Riesgo de pobreza de Eurostat (`ilc_iw01`), hasta 2025 |
| P4 | ¿Cuánto autoempleo joven hay y dónde? | Autoempleo de Eurostat (`lfsa_egaps`, `yth_empl_040`), hasta 2025 |
| P5 | ¿Emprenden más los hombres o las mujeres? | TEA del GEM, y autoempleo y riesgo de pobreza de Eurostat, por sexo |

**P1 compara España con 9 países, no con la UE entera.** El GEM no publica una media europea, así que la TEA solo existe país a país. Son los 9 países de la UE que tienen el GEM por persona los 8 años, de 2015 a 2022. La UE-27 entera sí sale en autoempleo y pobreza (P3 y P4), porque Eurostat la publica.

Al explorar las fuentes planteamos cuatro preguntas más, que se quedan para ampliar el trabajo: P2, cuántas empresas sobreviven; P6, en qué sectores se emprende; P7, qué estudios tienen los que emprenden, y P8, si influyen la financiación o la formación. Los datos para ellas están descargados y descritos en [`fichas/`](fichas/README.md).

## Arquitectura

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/arquitectura-oscuro.png">
  <img src="docs/arquitectura.png" alt="Arquitectura del proyecto. El GEM por persona y Eurostat se descargan con scripts de Bash y Python a datos/originales, y el GEM por país se exportó a mano. El job cargar_todo.kjb de Pentaho ejecuta todo en orden. Consulta Wikidata por SPARQL, guarda la respuesta en datos/intermedios y, si responde, la copia a datos/originales, y si falla sigue con la copia de antes. f1 limpia los cuatro bloques y escribe 7 CSV en datos/limpios, f2 une 4 de ellos en datos/unificado/emprendimiento.csv con 1.089 filas, f3 carga los 8 CSV en las tablas stg_ de staging en MySQL y f4 lee staging y carga el almacén, que antes se vacía. Con rdflib, generar_tripletas.py lee territorio.csv y emprendimiento.csv y escribe emprendimiento.ttl con 8.368 tripletas de schema.org, que comprueba comprobar_tripletas.py (C1 a C16). El cuaderno visualizaciones.ipynb del Apartado 6 lee el .ttl con SPARQL y dibuja los dos mapas y la gráfica V2.">
</picture>

Las fuentes se descargan con scripts a `datos/originales/`, tal cual. Desde ahí, un solo job de Pentaho, `cargar_todo.kjb`, lo hace todo en orden:

1. Consulta Wikidata por SPARQL. Si responde, guarda la respuesta en `datos/intermedios/` y la copia a `datos/originales/wikidata/`, y si no, sigue con la copia que había.
2. Limpia los cuatro bloques (`f1_`) y los une en un CSV (`f2_`).
3. Carga los ocho CSV en `staging` (`f3_`), vacía el almacén y carga la estrella leyendo de `staging` (`f4_`).

Después, `generar_tripletas.py` pasa con rdflib el CSV unificado (y `territorio.csv`) a schema.org, `comprobar_tripletas.py` lo comprueba (C1 a C16) y el cuaderno del Apartado 6 lee el `.ttl` con SPARQL.

El modelo tiene **un hecho, EMPRENDIMIENTO**: una fila es un país, en un año, para un perfil (sexo y grupo de edad). Las dimensiones son Territorio, Tiempo y Perfil. Sector se quedó fuera porque el GEM solo lo trae en 2020. El porqué de cada decisión está en [`DECISIONES.md`](DECISIONES.md), y lo que hizo cada transformación, con los problemas y cómo los resolvimos, en [`pentaho/EVIDENCIAS.md`](pentaho/EVIDENCIAS.md).

## Cómo responde al enunciado

La tabla relaciona cada apartado del enunciado con su sección de la memoria y con los ficheros del repositorio que lo desarrollan.

| Apartado | Peso | Memoria | En el repositorio |
|---|---|---|---|
| 1. Definir el proyecto (4W, objetivos, casos de uso y métricas) | 10 % | Apartado 1 | [`memoria/apartado-1.md`](memoria/apartado-1.md), versión extendida |
| 2. Necesidades de datos y selección de fuentes | 10 % | Apartado 2 | [`memoria/apartado-2.md`](memoria/apartado-2.md), [`fichas/`](fichas/README.md) y `datos/originales/` |
| 3. Almacén de datos (conceptual, lógico y físico) | 15 % | Apartado 3 | [`docs/esquema_conceptual.png`](docs/esquema_conceptual.png), [`sql/`](sql/) y el [diccionario de medidas](docs/diccionario_medidas.md) |
| 4. Limpieza, transformación y normalización con Pentaho | 20 % | Apartado 4 | [`pentaho/`](pentaho/README.md), con lo que hizo cada bloque en [`pentaho/EVIDENCIAS.md`](pentaho/EVIDENCIAS.md) |
| 5. Transformar los datos a tripletas con schema.org | 15 % | Apartado 5 | [`tripletas/emprendimiento.ttl`](tripletas/emprendimiento.ttl), `scripts/generar_tripletas.py` y la [guía del modelo](docs/guia_a5_03-12.pdf) |
| 6. Visualizar | 10 % | Apartado 6 | [`graficos/visualizaciones.ipynb`](graficos/visualizaciones.ipynb), con el mapa y la gráfica, y la [guía del apartado](docs/guia_a6_07-12.pdf) |
| 7. Memoria (10 páginas como máximo) | 5 % | [`memoria/memoria.pdf`](memoria/memoria.pdf) | Su LaTeX, `memoria/main.tex`, se compila con `pdflatex` (ver [Reproducir el trabajo](#reproducir-el-trabajo)) |
| 8. Repositorio reproducible, con licencia y referencias | 5 % | Apartado 8 | Este repositorio |

La exposición y defensa (10 %) está prevista para el 18/12/2026.

**Apartado 4.** Las siete tareas se hacen en Pentaho y cada una está documentada en las evidencias de su bloque, también las que no aplican, con la comprobación hecha: corregir errores, gestionar faltantes, reducir la redundancia, crear características, enriquecer (Wikidata), atípicos (caja, líneas por año y un [análisis con varias variables](pentaho/evidencias/atipicos.md)) y validar. Pentaho lee ficheros, una base de datos (`staging`) y un servicio web (Wikidata), y [un job](pentaho/evidencias/job.md) orquesta todo.

**Apartado 5.** 7 clases de schema.org (`Dataset`, `Observation`, `StatisticalVariable`, `Country`, `Person`, `Organization` y `PropertyValue`) para 1.215 observaciones de 4 variables en 10 países y la UE-27. `scripts/comprobar_tripletas.py` lo comprueba con 16 consultas SPARQL (C1 a C16), entre ellas que cada valor coincida con el CSV.

**Apartado 6.** Las dos visualizaciones salen de las tripletas con SPARQL, tras comprobar que dicen lo mismo que el CSV, y están en [`graficos/visualizaciones.ipynb`](graficos/visualizaciones.ipynb), que explica cada paso. El cuaderno junta lo mejor de las cuatro propuestas del grupo, hechas con las mismas comprobaciones (K1 a K9 de la [guía](docs/guia_a6_07-12.pdf)). Las respuestas a las preguntas, calculadas con los datos, están en [`graficos/respuestas.md`](graficos/respuestas.md).

**V1** es un mapa del autoempleo joven en 2025 (P4), hecho de las dos formas que vimos en clase: en Wikidata, con la consulta de GLAM Labs y nuestros datos en `VALUES` ([consulta](graficos/v1_mapa_wikidata.rq) y [enlace que abre el mapa](graficos/v1_mapa_wikidata.url)), y con Folium ([mapa interactivo](https://htmlpreview.github.io/?https://github.com/NikolasKaplan1/apd-emprendimiento-joven/blob/main/graficos/v1_mapa_folium.html), o con el botón de Binder). Los dos usan colores aptos para daltonismo y marcan aparte el valor poco fiable de Luxemburgo.

| V1 en Wikidata | V1 en Folium (el tamaño también crece con la tasa) |
|---|---|
| ![Mapa del autoempleo joven en Wikidata](graficos/v1_mapa_wikidata.png) | ![Mapa del autoempleo joven en Folium](graficos/v1_mapa_folium.png) |

**V2** tiene un panel por pregunta: el riesgo de pobreza de autónomos y asalariados de 2015 a 2025 (P3), la TEA joven de España con su margen de error frente al resto de países (P1) y la de hombres y mujeres (P5). La bajada de la pobreza de los autónomos de España en 2025 la comprobamos en el fichero original de Eurostat (apartado 5.1 del cuaderno).

![Riesgo de pobreza y emprendimiento de los jóvenes, 2015-2025](graficos/v2_evolucion.png)

## Fuentes de datos

| Fuente | Qué aporta | Hasta | Licencia |
|---|---|---|---|
| [GEM](https://www.gemconsortium.org/data), encuesta a adultos (APS) | Emprendimiento por persona (edad, sexo, estudios, sector) y por país | 2022 por persona, 2025 por país | No publica licencia. Lo citamos como fuente |
| [GEM](https://www.gemconsortium.org/data/key-nes), encuesta a expertos (NES) | Financiación, formación y políticas por país | 2025 | No publica licencia. Lo citamos como fuente |
| [Eurostat](https://ec.europa.eu/eurostat) | Autónomos por edad, sector y estudios, renta y pobreza por situación laboral, demografía de empresas, IA en empresas | 2025 | [CC BY 4.0](https://ec.europa.eu/eurostat/help/copyright-notice) |
| [INE](https://www.ine.es) | EPA (autónomos por edad), salarios por edad, DIRCE y sociedades mercantiles | 2026 T3 | [CC BY 4.0](https://ine.es/dyngs/AYU/index.htm?cid=125) |
| [Ministerio de Trabajo](https://www.mites.gob.es/es/estadisticas/mercado_trabajo/TAASS/welcome.htm) | Autónomos afiliados por edad, comunidad, antigüedad, altas y bajas | 09/2026 | [Reutilización libre citando la fuente](https://www.mites.gob.es/ficheros/ministerio/datosabiertos/AVISO_LEGAL.pdf) (Ley 37/2007) |
| [Seguridad Social](https://datos.gob.es/es/catalogo/e05072501-afiliados-medios-de-la-seguridad-social-por-sexo-cc-aa-y-regimen) | Afiliados por comunidad, edad y régimen (RETA) | 10/2026 | [CC BY 4.0](https://datos.gob.es/es/catalogo/e05072501-afiliados-medios-de-la-seguridad-social-por-sexo-cc-aa-y-regimen) |
| [Banco Mundial](https://data.worldbank.org) | Autónomos, paro joven, empresas nuevas, PIB per cápita y crédito | 2025 | [CC BY 4.0](https://www.worldbank.org/en/about/legal/Permissions) |
| [OCDE](https://www.oecd.org/en/data.html) | Altas, bajas y quiebras de empresas por trimestre | 2025 T2 | [Sin licencia abierta](https://www.oecd.org/en/about/terms-conditions.html) para los datos. Se pueden usar y consultar, con las restricciones de sus metadatos. Solo la usamos para explorar y la citamos como fuente |
| [Wikidata](https://www.wikidata.org) | Tabla de países para cruzar fuentes y enriquecer | — | [CC0](https://www.wikidata.org/wiki/Wikidata:Licensing) |

Cada fuente tiene su [ficha](fichas/README.md) (qué trae, años, columnas y problemas) y casi todas, su script de descarga. La excepción es el GEM por país, que exportamos a mano.

## Reproducir el trabajo

Todo se repite desde cero y da los mismos datos que hay en el repositorio. Lo probamos el 07/12/2026 en Ubuntu 26.04 con un clon vacío, bases vacías y un entorno de Python nuevo. Los comandos van desde la raíz del repositorio.

Hace falta **Pentaho Data Integration 10.2** (con Java 17; también funciona con la 21 y la 25), **MySQL 8** (probado con 8.0 y 8.4), **Python 3** (probado con 3.13 y 3.14) y Git. El driver de MySQL ya viene en la carpeta `lib` de Pentaho.

**1. Clonar y preparar Python.** En Windows, el entorno se activa con `.venv\Scripts\activate`.

```bash
git clone https://github.com/NikolasKaplan1/apd-emprendimiento-joven.git && cd apd-emprendimiento-joven
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

**2. Descargar el GEM por persona.** Es lo único que necesita el job y no está en GitHub, porque cada año pesa de 118 a 179 MB. El script baja los 8 años (2015 a 2022) de la [web del GEM](https://www.gemconsortium.org/data/sets?id=aps), sin registro, y pasa cada `.sav` a CSV sin tocarlo (unos 7 minutos, 8 líneas `OK`) y los deja en `datos/originales/gem_aps_persona_mundo/`. Con nuestras versiones salieron idénticos byte a byte. El resto de fuentes ya está en el repositorio. Los cuatro ficheros grandes que solo usamos para explorar se bajan como dice [`fichas/README.md`](fichas/README.md#ficheros-que-no-están-en-github).

```bash
python3 scripts/descargar_gem_aps.py
```

**3. Crear las bases de MySQL.** Con MySQL arrancado (en Ubuntu, `sudo systemctl start mysql`). Antes, en `sql/crear_usuario.sql` se cambian las dos `CAMBIA_ESTA_CLAVE` por una contraseña (ese cambio no se sube), y la misma se pone en `~/.kettle/kettle.properties` con una línea `DB_PASS=la_contraseña` (en Windows, `C:\Users\<usuario>\.kettle\`). Los scripts empiezan con `DROP SCHEMA IF EXISTS`, así que borran lo que hubiera.

```bash
sudo mysql -u root -p < sql/crear_staging.sql
sudo mysql -u root -p < sql/crear_almacen.sql
sudo mysql -u root -p < sql/crear_usuario.sql
```

- Con el MySQL de Ubuntu, la contraseña de `root` se deja vacía (Intro). Con el de Oracle se escribe la de `root`, después de la de `sudo`. Sin `-u root -p` el de Oracle da `ERROR 1045`, y sin `sudo` el de Ubuntu da `ERROR 1698`. En Windows, sin `sudo`.
- El usuario `apd` solo tiene permisos sobre `staging` y `almacen`. Si ya existía, el script le cambia la contraseña.

**4. Ejecutar el job.** Consulta Wikidata, limpia, unifica, carga `staging`, vacía el almacén y lo carga. Tarda medio minuto, acaba con `Kitchen - Finished!` y se puede repetir sin duplicar nada. Sin internet, usa la copia de Wikidata guardada.

```bash
<ruta>/data-integration/kitchen.sh -file="$PWD/pentaho/cargar_todo.kjb"
```

Si MySQL no está en `localhost:3306` o el usuario no es `apd`, se añade `-param:DB_HOST=...`, `-param:DB_PORT=...` o `-param:DB_USER=...`. También se puede abrir en Spoon y pulsar *Run*, pero Spoon solo lee `kettle.properties` al arrancar.

**5. Comprobar que sale lo mismo.**

| Comprobación | Resultado esperado |
|---|---|
| `git status` | Nada cambia en `datos/limpios/` ni en `datos/unificado/` |
| `PENTAHO_PAN=<ruta>/data-integration/pan.sh python3 scripts/validar_ktr.py f1_limpiar_gem_pais_territorio.ktr f1_limpiar_gem_persona.ktr f1_limpiar_pobreza.ktr f1_limpiar_autoempleo.ktr f2_unificar.ktr` | `TODO CUADRA` (cada `.ktr` lee todas las filas de su fichero) |
| `SELECT COUNT(*) FROM almacen.hecho_emprendimiento;` | 1.089 filas, como `datos/unificado/emprendimiento.csv` |

Son esperados dos cambios: `sql/crear_usuario.sql`, con la contraseña (`git restore sql/crear_usuario.sql` la quita), y `datos/originales/wikidata/paises_europa.csv` si Wikidata ha actualizado algo, como la población (y `datos/limpios/territorio.csv` si cambia la capital, las coordenadas o el nombre). A `validar_ktr.py` se le pasan solo los cinco del job, porque los de `pentaho/exploracion/` leen ficheros que no están en GitHub. `PENTAHO_PAN` no hace falta si Pentaho está en `~/Aplicaciones/Pentaho`.

**6. Generar y comprobar las tripletas.** Escribe `tripletas/emprendimiento.ttl` con 8.368 tripletas, idéntico al del repositorio, y pasa de C1 a C16 hasta `Todo cuadra.`.

```bash
python3 scripts/generar_tripletas.py && python3 scripts/comprobar_tripletas.py
```

**7. Generar las visualizaciones.** Ejecuta el cuaderno de arriba abajo y escribe en `graficos/` la consulta y el enlace de Wikidata, el mapa de Folium, la gráfica V2 y las respuestas. Si algo no cuadra se para con un error, y si todo va bien deja escrito `Todo cuadra: K1 a K9 se cumplen.` dentro del cuaderno.

```bash
jupyter nbconvert --to notebook --execute --inplace graficos/visualizaciones.ipynb
```

- Para ver el mapa de Folium al abrir el cuaderno, hay que marcarlo como de confianza (`jupyter trust graficos/visualizaciones.ipynb`) o abrir `graficos/v1_mapa_folium.html`. El de Wikidata se abre con `graficos/v1_mapa_wikidata.url`, y las capturas de los mapas se hacen a mano.
- Cambian, sin que cambie lo que se ve, `v1_mapa_folium.html` (identificadores aleatorios de Folium), `v2_evolucion.png` (unos píxeles) y el propio cuaderno.
- Sin instalar nada, el botón **launch binder** de arriba abre el cuaderno en [Binder](https://mybinder.org), como propone el Tema 9 (la primera vez tarda unos minutos).

**Gráficos de atípicos y memoria.** Los del Apartado 4 se rehacen con `python3 scripts/atipicos_varias_variables.py` y `scripts/grafico_caja.py` (ver `--help`), y los de pesos del bloque 1 con `python3 scripts/grafico_pesos.py`, que necesita los CSV del paso 2 (unos 1,2 GB). Pueden cambiar unos píxeles según matplotlib. La memoria se compila desde `memoria/` con `mkdir -p build` y dos veces `pdflatex -output-directory=build main.tex`, para que salga el índice.

## Estructura

```
├── datos/
│   ├── originales/<fuente>/   Cada fuente tal cual se descarga, sin tocar
│   ├── intermedios/           Salidas de Pentaho que se regeneran (no se suben)
│   ├── limpios/               Un CSV por bloque de limpieza y las tres dimensiones, en formato largo
│   └── unificado/             emprendimiento.csv, el CSV unificado que se carga en MySQL
├── fichas/                    Una ficha por fuente (qué trae, años, columnas y problemas) y un índice
├── scripts/                   Descarga de cada fuente, validación de los .ktr, gráficos de atípicos, esquema conceptual y tripletas
├── pentaho/
│   ├── exploracion/           Un .ktr por fuente para ver los datos antes de limpiar
│   ├── evidencias/            Lo que hizo cada bloque en las tareas del Apartado 4, con capturas y gráficos
│   ├── EVIDENCIAS.md          Índice de las evidencias
│   └── *.ktr, cargar_todo.kjb Limpieza (f1), unificación (f2), carga (f3 y f4) y el job, con rutas relativas
├── sql/                       Modelo de Workbench, scripts de las bases staging y almacen y del usuario apd
├── tripletas/                 emprendimiento.ttl, los datos en schema.org
├── graficos/                  El cuaderno del Apartado 6 y lo que genera: consulta y enlace de Wikidata, mapa de Folium, gráfica V2 y respuestas
├── memoria/                   La memoria en PDF (memoria.pdf), su LaTeX (main.tex y una sección por apartado) y la versión extendida de los apartados 1 y 2
├── docs/                      Arquitectura (PNG y su HTML editable), esquema conceptual, diccionario de medidas, diagrama del modelo del A5 y las guías del grupo (PDF y su LaTeX en docs/guias/)
├── DECISIONES.md              Cada decisión del grupo, con su fecha y su porqué
├── requirements.txt           Librerías de Python de los scripts y del cuaderno
├── LICENSE                    Licencia MIT del código
└── LICENSE-datos              Licencia CC BY 4.0 de los datos, la documentación y la memoria
```

## Reparto del trabajo

| Persona | Bloque de limpieza |
|---|---|
| Germán Hurtado Rodríguez | Bloque 1 (GEM por persona) |
| Nikolas Moses Kaplan | Bloque 2 (riesgo de pobreza, Tiempo y Perfil) |
| Rares Andrei Mocanu | Bloque 3 (autoempleo) |
| Alejandro Párraga Sánchez | Bloque 4 (GEM por país y Territorio) |

Lo demás lo hicimos entre los cuatro. Eso incluye la exploración de fuentes, el diseño conceptual, lógico y físico, la unificación (`f2_unificar`), el trabajo `.kjb`, la carga en MySQL, el diccionario de medidas, el análisis de atípicos y la memoria. Las decisiones están en [`DECISIONES.md`](DECISIONES.md).

## Cómo trabajamos

- Nadie sube directo a `main`. Cada cambio entra por *pull request* y lo revisa otro compañero antes de juntarlo.
- Cada decisión importante va a [`DECISIONES.md`](DECISIONES.md) con su fecha y su porqué, y lo que hizo cada transformación, con los problemas que encontramos y cómo los resolvimos, a [`pentaho/EVIDENCIAS.md`](pentaho/EVIDENCIAS.md).
- Para el Apartado 5 escribimos una guía común con el modelo y una comprobación automática. Cada uno hizo su propio generador, los comparamos y nos quedamos con el más completo.
- Sin contraseñas en el repositorio ni ficheros de más de 50 MB.

## Indicaciones del profesorado

| Fecha | Indicación |
|---|---|
| 16/10 | Explorar todas las columnas y quitar del diseño lo que no tenga datos. Buscar medidas como el capital social. La IA, solo como atributo de empresa |
| 23/10 | Un solo hecho, EMPRENDIMIENTO, con la persona como dimensión. Empezar sencillo y ampliar si hay datos |
| 23/10 | Un almacén intermedio (`staging`) antes del almacén final. Pentaho obligatorio y Python solo justificado |
| 30/10 | Integrar el GEM por persona y por país. Periodo común 2019-2022, salvo fuentes con datos reales más recientes (el 06/11 pasó a 2015-2025, al entrar el GEM por persona mundial, con datos desde 2015) |
| 30/10 | Todas las tareas del Apartado 4 son obligatorias. Si una no aplica, se justifica que se ha comprobado |
| 06/11 | Pentaho también para orquestar. Un dato que falta se consigue o se renuncia a él. Quitar lo que no aporta al problema cuenta como redundancia. Basta con una técnica de características (un *split* ya cumple). Enriquecer es añadir variables valiosas, como la latitud y la longitud. Los atípicos se miran con al menos dos gráficos y la decisión se escribe. Validar rangos, formatos y dominios |
| 13/11 | El trabajo `.kjb` es el punto 3 del Apartado 4 y es obligatorio. Se hace después de unificar, con un inicio, un *Set variables*, las transformaciones en orden y un fin. Los atípicos ya están cubiertos con la caja y el RIC, y mirar varias variables a la vez es opcional. Hay que explicar por qué la TEA calculada no cuadra con la publicada. Cerrar hasta el Apartado 4 antes de la memoria |
| 20/11 | Profesor Gustavo: el Apartado 6 tiene que aprovechar lo hecho en el 5, así que las visualizaciones salen de las tripletas |
| 27/11 | Profesor Gustavo: en el Apartado 5 no hace falta pasarlo todo a tripletas. Basta con lo que responde a las preguntas y con dos o tres clases de schema.org |
| 01/12 | Con el profesor Gustavo comentamos la licencia y elegimos CC BY 4.0 para los datos elaborados y la memoria, y MIT para el código |
| 04/12 | Profesor Gustavo, revisión del Apartado 5: añadir un `Dataset` que envuelva los datos (quién los hizo, título y licencia) y relacionar la observación con personas y organizaciones |
| 06/12 | Revisión del borrador de la memoria (apartados 1 a 4). La pregunta principal y la P3 tienen que hablar de riesgos, no de si emprender «compensa», porque con nuestros datos no se puede medir. Dar el tamaño de la muestra del GEM en cada grupo. Poner en la memoria los gráficos de atípicos que justifican la decisión |

## Fechas

| Qué | Fecha |
|---|---|
| Entrega (datos, código y memoria) | 11/12/2026 |
| Exposición y defensa, 30 minutos, hablamos los cuatro | 18/12/2026, por la mañana |

## Licencia

Las dos licencias dejan usar, copiar y modificar el trabajo, también con fines comerciales, siempre que se cite a los autores.

| Qué | Licencia |
|---|---|
| Código (`scripts/`, `pentaho/`, `sql/` y el programa de las tripletas) | [MIT](LICENSE) |
| Datos elaborados por nosotros (`datos/limpios/`, `datos/unificado/`, las tripletas y los gráficos), documentación y memoria | [CC BY 4.0](LICENSE-datos) |
| Datos originales (`datos/originales/`) | La de su fuente, en la tabla de fuentes |

Elegimos CC BY 4.0 tras comentarlo con el profesor Gustavo, porque permite reutilizar los datos y obliga a citar a quien los preparó, como los datos abiertos que usamos. Para el código, MIT, porque Creative Commons no recomienda sus licencias para software.

## Referencias

- Global Entrepreneurship Monitor. *Adult Population Survey* y *National Expert Survey*. https://www.gemconsortium.org/data
- Eurostat. Base de datos de difusión. https://ec.europa.eu/eurostat/data/database
- Instituto Nacional de Estadística. EPA, Encuesta Anual de Estructura Salarial, DIRCE y Sociedades Mercantiles. https://www.ine.es
- Ministerio de Trabajo y Economía Social. Estadística de personas trabajadoras por cuenta propia afiliadas a la Seguridad Social. https://www.mites.gob.es/es/estadisticas/mercado_trabajo/TAASS/welcome.htm
- Seguridad Social. Afiliados medios, vía datos.gob.es. https://datos.gob.es
- Banco Mundial. World Development Indicators. https://data.worldbank.org
- OCDE. Timely Indicators of Entrepreneurship. https://data-explorer.oecd.org
- Wikidata. https://www.wikidata.org
- schema.org. https://schema.org

## Autores

Rares Andrei Mocanu · Nikolas Moses Kaplan · Alejandro Párraga Sánchez · Germán Hurtado Rodríguez
