# Reproducir el trabajo

Guía completa, paso a paso, para repetir todo el proceso desde un clon vacío. El resumen está en el [README](../README.md#reproducir-el-trabajo).

Todo el proceso se puede repetir desde cero en otro ordenador y da los mismos datos que hay en este repositorio. Lo comprobamos el 07/12/2026 en Ubuntu 26.04, siguiendo estos pasos tal cual. Los comandos se escriben en una terminal, desde la raíz del repositorio salvo que se diga otra cosa.

## Lo que hace falta

| Programa | Versión | Para qué |
|---|---|---|
| Pentaho Data Integration | 10.2 | Limpiar, unificar y cargar (Spoon y `kitchen.sh`) |
| Java (OpenJDK) | 17, la que pide Pentaho 10.2. También funciona con la 21 y la 25 | Arrancar Pentaho |
| MySQL | 8 (probado con 8.0 y 8.4) | Las bases `staging` y `almacen` |
| Python | 3 (probado con 3.13 y 3.14) | Descargas, gráficos y tripletas |
| Git | Cualquiera | Clonar el repositorio |

El driver de MySQL ya viene en la carpeta `lib` de Pentaho 10.2.

## 1. Clonar el repositorio y preparar Python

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

## 2. Descargar el GEM por persona

Son los únicos datos que necesita el job y que no están en GitHub, porque pesan entre 118 y 179 MB cada año. El script baja los 8 años (2015 a 2022) de la [web del GEM](https://www.gemconsortium.org/data/sets?id=aps), que no pide registro, y pasa cada `.sav` de SPSS a CSV sin tocar nada. Tarda unos 7 minutos.

```bash
python3 scripts/descargar_gem_aps.py
```

Salen 8 líneas `OK`, una por año, y los CSV quedan en `datos/originales/gem_aps_persona_mundo/`. Con las versiones de Python y de las librerías con las que lo probamos, salieron idénticos, byte a byte, a los que usamos en el trabajo. `requirements.txt` fija solo la versión mínima, así que con otras versiones podría cambiar algún detalle del formato.

El resto de fuentes ya está en el repositorio. Casi todas tienen su script de descarga en `scripts/` por si se quieren actualizar. La excepción es el GEM por país (`datos/originales/gem_indicadores_pais/`), que exportamos a mano desde [su web](https://www.gemconsortium.org/data/key-aps). Los cuatro ficheros grandes que solo se usaron para explorar no están en GitHub, porque pasan de 45 MB. Cómo bajarlos está en [`fichas/README.md`](../fichas/README.md#ficheros-que-no-están-en-github).

## 3. Crear las bases de MySQL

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

## 4. Ejecutar el job

Desde la terminal, con la ruta de la carpeta `data-integration` de Pentaho:

```bash
<ruta>/data-integration/kitchen.sh -file="$PWD/pentaho/cargar_todo.kjb"
```

Si MySQL no está en `localhost:3306` o el usuario no es `apd`, se añade cada valor con `-param:`, por ejemplo `-param:DB_HOST=otro_servidor -param:DB_PORT=3307`.

También se puede abrir `pentaho/cargar_todo.kjb` en Spoon y pulsar *Run*. Spoon lee `kettle.properties` solo al arrancar, así que si estaba abierto hay que cerrarlo del todo (*File → Exit*).

El job consulta Wikidata, limpia, unifica, copia todo en `staging`, vacía el almacén y lo carga leyendo de `staging`. Tarda alrededor de medio minuto y termina con `Kitchen - Finished!`. Si no hay internet, sigue con la copia de Wikidata guardada en `datos/originales/wikidata/`. Se puede lanzar las veces que haga falta, porque antes de cargar vacía el almacén y no duplica nada.

## 5. Comprobar que sale lo mismo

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

## 6. Generar y comprobar las tripletas

```bash
python3 scripts/generar_tripletas.py
```

```bash
python3 scripts/comprobar_tripletas.py
```

El primero escribe `tripletas/emprendimiento.ttl` con 8.368 tripletas, y el segundo pasa las comprobaciones del contrato del Apartado 5 (C1 a C16, de las que la C12 solo enseña el total de tripletas) y termina con `Todo cuadra.`. El `.ttl` sale idéntico al del repositorio.

## 7. Generar las visualizaciones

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

También se puede abrir sin instalar nada con el botón **launch binder** del [README](../README.md) o con [este enlace](https://mybinder.org/v2/gh/NikolasKaplan1/apd-emprendimiento-joven/main?labpath=graficos%2Fvisualizaciones.ipynb). [Binder](https://mybinder.org) es un servicio gratuito que copia el repositorio, instala las librerías de `requirements.txt` y abre el cuaderno en el navegador, listo para ejecutar. Es lo que propone el Tema 9 para que otros puedan repetir un cuaderno. La primera vez tarda unos minutos en prepararse, y solo funciona con el repositorio público.

## Gráficos de atípicos y memoria

Los gráficos del Apartado 4 se rehacen con `python3 scripts/atipicos_varias_variables.py` y con `scripts/grafico_caja.py`, que explica su uso con `--help`, y dan las mismas tablas que `pentaho/evidencias/`. Los dos gráficos de pesos del bloque 1 se rehacen con `python3 scripts/grafico_pesos.py`, que necesita los ocho CSV del GEM por persona del [paso 2](#2-descargar-el-gem-por-persona) (unos 1,2 GB). Las imágenes pueden cambiar unos píxeles según la versión de matplotlib, sin que se note a la vista. La memoria se compila con `pdflatex` desde `memoria/`, con `mkdir -p build` (la carpeta no se sube) y después `pdflatex -output-directory=build main.tex` dos veces para que salga el índice.
