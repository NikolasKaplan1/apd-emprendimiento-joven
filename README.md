# Emprender siendo joven en España frente a Europa

![Asignatura](https://img.shields.io/badge/UA-Adquisición%20y%20Preparación%20de%20Datos-0b5394)
![Pentaho](https://img.shields.io/badge/ETL-Pentaho%2010.2-f39c12)
![MySQL](https://img.shields.io/badge/Almacén-MySQL%208-4479a1)
![schema.org](https://img.shields.io/badge/RDF-schema.org-a31f34)
[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/NikolasKaplan1/apd-emprendimiento-joven/main?labpath=graficos%2Fvisualizaciones.ipynb)

Trabajo en grupo de **Adquisición y Preparación de Datos** (3.º del Grado en Ingeniería en Inteligencia Artificial, Universidad de Alicante, curso 2026-2027).

> **¿Cómo es emprender joven en España frente a otros países de la UE, qué riesgos tiene y para quién?**

Exploramos nueve fuentes públicas y elegimos tres, el GEM, Eurostat y Wikidata, que integramos en un almacén de datos en MySQL. La limpieza, la transformación y la carga se hacen con Pentaho en un solo job. El almacén compara a España con 9 países de la UE (y con la UE-27 en las medidas de Eurostat) de 2015 a 2025, en 1.089 filas. Después publicamos los datos como 8.368 tripletas de schema.org y respondemos a las preguntas con dos visualizaciones.

Todo se puede reproducir desde cero con los pasos de [Reproducir el trabajo](#reproducir-el-trabajo), y con las versiones con las que lo probamos da los mismos ficheros que hay en este repositorio.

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

Las fuentes abiertas se descargan con scripts (de Bash, y de Python el GEM por persona) y se guardan tal cual en `datos/originales/`. Desde ahí todo lo hace Pentaho con un solo job, `cargar_todo.kjb`. Consulta Wikidata y, si responde, guarda la respuesta en `datos/intermedios/` y la copia a `datos/originales/wikidata/`. Si no responde, sigue con la copia que ya había. Después limpia los cuatro bloques (`f1_`) y los unifica en un CSV (`f2_`). La carga en MySQL va en dos pasos. Primero `f3_` lleva a `staging` los ocho CSV (los siete de `datos/limpios/` y el unificado), y después, tras vaciar el almacén, `f4_` carga el almacén en estrella. Por último, `generar_tripletas.py` publica con rdflib el CSV unificado como tripletas de schema.org, y toma de `datos/limpios/territorio.csv` los datos de cada país. `comprobar_tripletas.py` comprueba el `.ttl` (C1 a C16), y el cuaderno del Apartado 6 lo lee con SPARQL para dibujar las dos visualizaciones.

El modelo tiene **un hecho, EMPRENDIMIENTO**, en el que una fila es un país, en un año, para un perfil (sexo y grupo de edad). Las dimensiones son Territorio, Tiempo y Perfil, y Sector se quedó fuera porque en el GEM solo viene en 2020. Se integran el GEM por persona (hasta 2022), el GEM por país (hasta 2025) y Eurostat (hasta 2025). Las decisiones de diseño y de limpieza, con su porqué, están en [`DECISIONES.md`](DECISIONES.md), y lo que hizo cada transformación, con los problemas que encontramos y cómo los resolvimos, en [`pentaho/EVIDENCIAS.md`](pentaho/EVIDENCIAS.md).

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
| 7. Memoria (10 páginas como máximo) | 5 % | [`memoria/memoria.pdf`](memoria/memoria.pdf) | Su LaTeX, `memoria/main.tex`, se compila con `pdflatex` (ver abajo) |
| 8. Repositorio reproducible, con licencia y referencias | 5 % | Apartado 8 | Este repositorio |

La exposición y defensa (10 %) está prevista para el 18/12/2026.

**Apartado 4.** Las siete tareas se hacen en Pentaho y cada una queda documentada en las evidencias de su bloque, también las que no aplican, con la comprobación hecha: corregir errores, gestionar faltantes, reducir la redundancia, crear características nuevas, enriquecer (Wikidata), detectar y tratar atípicos (con un gráfico de caja y uno de líneas por año, y un [análisis con varias variables](pentaho/evidencias/atipicos.md)) y validar. Pentaho lee ficheros, una base de datos (`staging`) y un servicio web (Wikidata), y un job (`.kjb`) orquesta todas las transformaciones. [Cómo funciona el job](pentaho/evidencias/job.md).

**Apartado 5.** El modelo usa 7 clases de schema.org: `Dataset`, `Observation`, `StatisticalVariable`, `Country`, `Person`, `Organization` y `PropertyValue`. Son 1.215 observaciones de 4 variables en 10 países y la UE-27. `scripts/comprobar_tripletas.py` comprueba el `.ttl` con 16 consultas SPARQL (C1 a C16), entre ellas que cada valor sea el mismo que en el CSV.

**Apartado 6.** Las dos visualizaciones salen de las tripletas con SPARQL, después de comprobar que dicen lo mismo que el CSV, y están en un cuaderno, [`graficos/visualizaciones.ipynb`](graficos/visualizaciones.ipynb), que explica cada paso. Cada uno hizo su propuesta en su rama con las mismas comprobaciones (K1 a K9 de la [guía](docs/guia_a6_07-12.pdf)), y el cuaderno junta lo mejor de las cuatro (`DECISIONES.md`, 10/12). Las respuestas a las cuatro preguntas, calculadas con los datos, están en [`graficos/respuestas.md`](graficos/respuestas.md).

**V1** es un mapa del autoempleo joven en 2025 (P4), hecho de las dos formas que vimos en clase: en Wikidata, a partir de la consulta de GLAM Labs con nuestros datos en `VALUES` ([consulta](graficos/v1_mapa_wikidata.rq) y [enlace que abre el mapa](graficos/v1_mapa_wikidata.url)), y con Folium ([mapa interactivo](https://htmlpreview.github.io/?https://github.com/NikolasKaplan1/apd-emprendimiento-joven/blob/main/graficos/v1_mapa_folium.html), que GitHub no dibuja y se abre así, o con el botón de Binder de arriba). Los dos usan los mismos colores, aptos para daltonismo, y marcan aparte el valor poco fiable de Luxemburgo.

| V1 en Wikidata | V1 en Folium (el tamaño también crece con la tasa) |
|---|---|
| ![Mapa del autoempleo joven en Wikidata](graficos/v1_mapa_wikidata.png) | ![Mapa del autoempleo joven en Folium](graficos/v1_mapa_folium.png) |

**V2** es una gráfica de tres paneles con un panel por pregunta: el riesgo de pobreza de autónomos y asalariados de 2015 a 2025 (P3), la TEA joven de España con su margen de error frente al resto de países (P1) y la de hombres y mujeres (P5). La bajada de la pobreza de los autónomos de España en 2025 la comprobamos en el fichero original de Eurostat antes de dibujarla (apartado 5.1 del cuaderno).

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

Cada fuente tiene su ficha (qué trae, años, columnas y problemas detectados) y casi todas tienen su script de descarga. La excepción es el GEM por país, que exportamos a mano.

## Reproducir el trabajo

Todo el proceso se puede repetir desde cero en otro ordenador y da los mismos datos que hay en este repositorio. Lo comprobamos el 07/12/2026 en Ubuntu 26.04, siguiendo estos pasos tal cual. Los comandos se escriben en una terminal, desde la raíz del repositorio salvo que se diga otra cosa.

### Lo que hace falta

| Programa | Versión | Para qué |
|---|---|---|
| Pentaho Data Integration | 10.2 | Limpiar, unificar y cargar (Spoon y `kitchen.sh`) |
| Java (OpenJDK) | 17, la que pide Pentaho 10.2. También funciona con la 21 y la 25 | Arrancar Pentaho |
| MySQL | 8 (probado con 8.0 y 8.4) | Las bases `staging` y `almacen` |
| Python | 3 (probado con 3.13 y 3.14) | Descargas, gráficos y tripletas |
| Git | Cualquiera | Clonar el repositorio |

El driver de MySQL ya viene en la carpeta `lib` de Pentaho 10.2.

### 1. Clonar el repositorio y preparar Python

```bash
git clone https://github.com/NikolasKaplan1/apd-emprendimiento-joven.git
```

```bash
cd apd-emprendimiento-joven
```

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

`.venv/` está en el `.gitignore`. En Windows, el entorno se activa con `.venv\Scripts\activate`.

### 2. Descargar el GEM por persona

Son los únicos datos que necesita el job y que no están en GitHub, porque pesan entre 118 y 179 MB cada año. El script baja los 8 años (2015 a 2022) de la [web del GEM](https://www.gemconsortium.org/data/sets?id=aps), que no pide registro, y pasa cada `.sav` de SPSS a CSV sin tocar nada. Tarda unos 7 minutos.

```bash
python3 scripts/descargar_gem_aps.py
```

Salen 8 líneas `OK`, una por año, y los CSV quedan en `datos/originales/gem_aps_persona_mundo/`. Con las versiones de Python y de las librerías con las que lo probamos, salieron idénticos, byte a byte, a los que usamos en el trabajo. `requirements.txt` fija solo la versión mínima, así que con otras versiones podría cambiar algún detalle del formato.

El resto de fuentes ya está en el repositorio. Casi todas tienen su script de descarga en `scripts/` por si se quieren actualizar. La excepción es el GEM por país (`datos/originales/gem_indicadores_pais/`), que exportamos a mano desde [su web](https://www.gemconsortium.org/data/key-aps). Los cuatro ficheros grandes que solo se usaron para explorar no están en GitHub, porque pasan de 45 MB. Cómo bajarlos está en [`fichas/README.md`](fichas/README.md#ficheros-que-no-están-en-github).

### 3. Crear las bases de MySQL

Con MySQL arrancado (en Ubuntu, `sudo systemctl start mysql`), se crean las dos bases con el usuario `root`. Los tres comandos de este paso usan `sudo mysql -u root -p`, que vale para los dos casos que nos hemos encontrado. Con el MySQL de los paquetes de Ubuntu, `root` entra por el usuario del sistema y, cuando pide la contraseña, se pulsa Intro sin escribir nada. Con el MySQL Community Server de Oracle, `root` tiene contraseña y se escribe esa. Sin `-u root -p`, el de Oracle da `ERROR 1045 Access denied`, y sin `sudo`, el de Ubuntu da `ERROR 1698`. Con el de Oracle salen dos contraseñas seguidas: primero la de tu usuario de Linux (la de `sudo`) y después la de `root` de MySQL. En Windows no hay `sudo`, así que los tres comandos se escriben sin él (`mysql -u root -p < sql/...`). Los dos scripts empiezan con `DROP SCHEMA IF EXISTS`, así que borran lo que hubiera en `staging` y `almacen`.

```bash
sudo mysql -u root -p < sql/crear_staging.sql
```

```bash
sudo mysql -u root -p < sql/crear_almacen.sql
```

Pentaho entra con un usuario propio, `apd`, que solo tiene permisos sobre esas dos bases. Antes de crearlo, se cambian las dos `CAMBIA_ESTA_CLAVE` de `sql/crear_usuario.sql` por la contraseña que se quiera. Ese cambio no se sube. Si el usuario ya existía, el script le pone la contraseña nueva, así que no hay que borrarlo antes.

```bash
sudo mysql -u root -p < sql/crear_usuario.sql
```

La misma contraseña se pone en `~/.kettle/kettle.properties`, con una línea `DB_PASS=la_contraseña`. Ese archivo es de cada ordenador y no está en el repositorio (en Windows, `C:\Users\<usuario>\.kettle\kettle.properties`). `.kettle` es una carpeta oculta de la carpeta personal, que en el explorador de archivos se ve con Ctrl+H. Si ya existe, la contraseña que tiene se ve así:

```bash
grep DB_PASS ~/.kettle/kettle.properties
```

El job usa además `DB_HOST=localhost`, `DB_PORT=3306` y `DB_USER=apd`. Son parámetros del job con ese valor por defecto, que tapa lo que se ponga en `kettle.properties`, así que para cambiarlos se pasan al lanzarlo (paso 4).

### 4. Ejecutar el job

Desde la terminal, con la ruta de la carpeta `data-integration` de Pentaho:

```bash
<ruta>/data-integration/kitchen.sh -file="$PWD/pentaho/cargar_todo.kjb"
```

Si MySQL no está en `localhost:3306` o el usuario no es `apd`, se añade cada valor con `-param:`, por ejemplo `-param:DB_HOST=otro_servidor -param:DB_PORT=3307`.

También se puede abrir `pentaho/cargar_todo.kjb` en Spoon y pulsar *Run*. Spoon lee `kettle.properties` solo al arrancar, así que si estaba abierto hay que cerrarlo del todo (*File → Exit*).

El job consulta Wikidata, limpia, unifica, copia todo en `staging`, vacía el almacén y lo carga leyendo de `staging`. Tarda alrededor de medio minuto y termina con `Kitchen - Finished!`. Si no hay internet, sigue con la copia de Wikidata guardada en `datos/originales/wikidata/`. Se puede lanzar las veces que haga falta, porque antes de cargar vacía el almacén y no duplica nada.

### 5. Comprobar que sale lo mismo

| Comprobación | Cómo | Resultado esperado |
|---|---|---|
| Los CSV que genera el job son los del repositorio | `git status` | Ningún cambio en `datos/limpios/` ni en `datos/unificado/` |
| Cada `.ktr` del job lee todas las filas de su fichero | `validar_ktr.py`, con el comando de debajo | `TODO CUADRA` |
| El almacén está cargado | `SELECT COUNT(*) FROM almacen.hecho_emprendimiento;` en MySQL | 1.089 filas, las mismas que `datos/unificado/emprendimiento.csv` |

`git status` sí enseña dos cambios esperados en este paso (los del paso 7 están al final de ese paso). `sql/crear_usuario.sql` lleva la contraseña del paso 3, que no se sube (`git restore sql/crear_usuario.sql` la quita). Y `datos/originales/wikidata/paises_europa.csv` cambia si Wikidata ha actualizado algún dato desde nuestra consulta, como la población. Si lo que cambia es la capital, las coordenadas o el nombre de algún país, también cambia `datos/limpios/territorio.csv`.

`validar_ktr.py` vuelve a ejecutar cada `.ktr` con `pan.sh` (por eso reescribe `datos/limpios/` con lo mismo) y compara sus filas con las del fichero. Se le pasan los cinco del job, porque sin argumentos valida también los de `pentaho/exploracion/`, que leen los ficheros grandes que no están en GitHub. Si Pentaho no está en `~/Aplicaciones/Pentaho`, se le da la ruta de `pan.sh` con `PENTAHO_PAN`:

```bash
PENTAHO_PAN=<ruta>/data-integration/pan.sh python3 scripts/validar_ktr.py f1_limpiar_gem_pais_territorio.ktr f1_limpiar_gem_persona.ktr f1_limpiar_pobreza.ktr f1_limpiar_autoempleo.ktr f2_unificar.ktr
```

### 6. Generar y comprobar las tripletas

```bash
python3 scripts/generar_tripletas.py
```

```bash
python3 scripts/comprobar_tripletas.py
```

El primero escribe `tripletas/emprendimiento.ttl` con 8.368 tripletas, y el segundo pasa las comprobaciones del contrato del Apartado 5 (C1 a C16, de las que la C12 solo enseña el total de tripletas) y termina con `Todo cuadra.`. El `.ttl` sale idéntico al del repositorio.

### 7. Generar las visualizaciones

```bash
jupyter nbconvert --to notebook --execute --inplace graficos/visualizaciones.ipynb
```

Ejecuta el cuaderno del Apartado 6 de arriba abajo. Comprueba que las tripletas y el CSV dicen lo mismo y escribe en `graficos/` la consulta y el enlace del mapa de Wikidata, el mapa de Folium, la gráfica V2 y las respuestas. En la terminal acaba con una línea `Writing` y los bytes escritos, sin más. Eso quiere decir que ha cuadrado, porque si algo no cuadra se para con un error. El mensaje final, `Todo cuadra: K1 a K9 se cumplen.`, queda escrito dentro del cuaderno y se ve al abrirlo. Las dos capturas de los mapas se hacen a mano, porque los mapas se dibujan en el navegador.

Al abrir el cuaderno después de ejecutarlo así, Jupyter no dibuja el mapa de Folium, porque el cuaderno no está marcado como de confianza. Se marca con este comando, o se abre `graficos/v1_mapa_folium.html` en el navegador:

```bash
jupyter trust graficos/visualizaciones.ipynb
```

El mapa de Wikidata no está en el cuaderno. Se abre con `graficos/v1_mapa_wikidata.url`.

Después de este paso, `git status` enseña tres cambios más que también son esperados, y ninguno cambia lo que se ve:

| Archivo | Por qué cambia |
|---|---|
| `graficos/v1_mapa_folium.html` | Folium pone identificadores aleatorios a cada elemento del mapa |
| `graficos/v2_evolucion.png` | Cambian unos pocos píxeles según el ordenador |
| `graficos/visualizaciones.ipynb` | Lleva dentro el mapa y la gráfica, que cambian igual, y la versión de Python con la que se ejecutó |

También se puede abrir sin instalar nada con el botón **launch binder** de arriba. [Binder](https://mybinder.org) es un servicio gratuito que copia el repositorio, instala las librerías de `requirements.txt` y abre el cuaderno en el navegador, listo para ejecutar. Es lo que propone el Tema 9 para que otros puedan repetir un cuaderno. La primera vez tarda unos minutos en prepararse, y solo funciona con el repositorio público.

### Gráficos de atípicos y memoria

Los gráficos del Apartado 4 se rehacen con `python3 scripts/atipicos_varias_variables.py` y con `scripts/grafico_caja.py`, que explica su uso con `--help`, y dan las mismas tablas que `pentaho/evidencias/`. Los dos gráficos de pesos del bloque 1 se rehacen con `python3 scripts/grafico_pesos.py`, que necesita los ocho CSV del GEM por persona del [paso 2](#2-descargar-el-gem-por-persona) (unos 1,2 GB). Las imágenes pueden cambiar unos píxeles según la versión de matplotlib, sin que se note a la vista. La memoria se compila con `pdflatex` desde `memoria/`, con `mkdir -p build` (la carpeta no se sube) y después `pdflatex -output-directory=build main.tex` dos veces para que salga el índice.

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
| 30/10 | Integrar el GEM por persona y por país. Periodo común 2019-2022, salvo fuentes con datos reales más recientes. El 06/11 lo ampliamos a 2015-2025 al entrar el GEM por persona mundial, que tiene datos reales desde 2015 ([`DECISIONES.md`](DECISIONES.md)) |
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

Usamos dos licencias, según lo que sea cada cosa. Las dos dejan usar, copiar y modificar el trabajo, también con fines comerciales, siempre que se cite a los autores.

| Qué | Licencia |
|---|---|
| Código (`scripts/`, `pentaho/`, `sql/` y el programa de las tripletas) | [MIT](LICENSE) |
| Datos elaborados por nosotros (`datos/limpios/`, `datos/unificado/`, las tripletas y los gráficos), documentación y memoria | [CC BY 4.0](LICENSE-datos) |
| Datos originales (`datos/originales/`) | La de su fuente, en la tabla de fuentes |

Elegimos CC BY 4.0 después de comentarlo con el profesor Gustavo, porque permite reutilizar los datos y obliga a citar a quien los preparó, que es el espíritu de los datos abiertos con los que trabajamos. Para el código preferimos MIT, porque Creative Commons no recomienda sus licencias para software y MIT es la habitual en código abierto.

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
