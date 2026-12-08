# Apartado 2 · Analizar y evaluar las necesidades de datos

Este apartado cuenta qué datos necesitábamos para responder a las preguntas del [Apartado 1](apartado-1.md), qué calidad tenían que tener, qué fuentes miramos y cuáles elegimos al final. También cuenta cómo cambiaron las preguntas al ver los datos que había de verdad, que es algo que el enunciado pide explicar. Sigue las tareas del enunciado en su orden.

## 1. Qué datos necesitamos

Cada pregunta de la v1 pide un dato distinto. Lo que tienen en común es que tienen que poder separarse por **país, año, sexo y edad**, porque esas son las dimensiones del almacén (Territorio, Tiempo y Perfil).

| Pregunta | Qué dato hace falta | Tipo de dato | Nivel de detalle |
|---|---|---|---|
| P1 · ¿Se emprende más o menos en España que en otros países de la UE? | Personas que están montando un negocio (TEA) | Tasa, en % de adultos | Por persona, para calcularla con la edad que queramos, y por país, para compararla con la oficial |
| P3 · ¿Qué diferencia de riesgo de pobreza hay entre un joven autónomo y uno asalariado? | Riesgo de pobreza de autónomos y de asalariados | Tasa, en % | Por país, con tramo joven |
| P4 · ¿Cuánto autoempleo joven hay y dónde? | Autónomos y ocupados | Recuento, en miles de personas | Por país, con tramo joven |
| P5 · ¿Emprenden más los hombres o las mujeres? | Los mismos datos, separados por sexo | Las mismas | Con hombre, mujer y total |
| Todas | Una lista de países con códigos que sirvan para cruzar fuentes y con datos para enriquecer (capital, coordenadas, identificador) | Tabla de referencia | Un país por fila |

### Tipo y formato de cada fuente

Usamos la clasificación del Tema 4 (estructurados, semiestructurados y no estructurados).

| Fuente | Formato en que llega | Clase (Tema 4) | Cómo la conseguimos |
|---|---|---|---|
| GEM por persona (mundo) | CSV, una fila por encuestado y entre 258 y 500 columnas según el año | Estructurado | Descarga a mano de la web del GEM |
| GEM por persona (UE) | `.sav` de SPSS | Estructurado, pero en un formato que Pentaho no lee | Se pasa a CSV con `scripts/gem_sav_a_csv.py`, el único Python que la profesora aceptó para la ETL |
| GEM por país | CSV exportado de la web del GEM | Estructurado | Descarga a mano |
| Eurostat | SDMX-CSV desde su API | Estructurado, en formato largo (una fila por valor, con su bandera de calidad) | `scripts/descargar_eurostat.sh` |
| Wikidata | Respuesta de una consulta SPARQL en CSV | Datos abiertos enlazados. La respuesta es una tabla, pero viene de un grafo | Entrada *HTTP* del job de Pentaho y `scripts/descargar_wikidata_paises.sh`, que dan el mismo fichero |

Las fuentes que no entraron en la v1 llegan en otros formatos (CSV con `;` y decimales con coma en el INE, Excel con la cabecera en dos filas en el Ministerio de Trabajo, CSV con líneas de título en el Banco Mundial y la Seguridad Social). Cómo se abre cada una en Pentaho está en [`fichas/README.md`](../fichas/README.md#cómo-abrir-cada-fuente-en-pentaho).

## 2. Requisitos de calidad

Antes de elegir fuentes nos pusimos unos requisitos. Una fuente que no los cumplía se quedaba fuera de la v1, aunque tuviera datos interesantes. Los requisitos salen de lo que el Tema 4 pide a la adquisición (fuentes fiables, datos relevantes y representativos, cumplimiento legal y principios FAIR-R) y de las propias preguntas.

| Requisito | Por qué lo pedimos | Cómo lo cumplimos |
|---|---|---|
| **Fuente oficial o reconocida** | La respuesta solo vale si el dato es fiable | Eurostat es la oficina estadística de la UE, y el GEM es la encuesta de referencia sobre emprendimiento en el mundo |
| **Tramo joven común** | Si cada fuente llama joven a una edad distinta, las preguntas mezclan personas distintas | Joven es de 20 a 29 años, el único tramo que tienen las tres fuentes. En `ilc_iw01`, los autónomos de 20 a 24 están vacíos en 59 de 121 filas y los de 20 a 29 solo en 11 |
| **Separado por sexo** | Lo pide la P5 | Las tres fuentes del hecho traen hombre, mujer y total |
| **Comparable entre países** | P1, P3 y P4 comparan España con otros países | Eurostat y el GEM usan la misma metodología en todos los países. Las fuentes que solo traen España (INE, Ministerio, Seguridad Social) se quedan fuera de la v1 por eso |
| **Cobertura temporal larga** | Hay que ver cómo cambia cada medida, con la COVID en medio | De 2015 a 2025 en Eurostat y en el GEM por país, y de 2015 a 2022 en el GEM por persona |
| **Muestra representativa** | Una tasa sacada de una encuesta sin pesos no representa al país | El GEM por persona trae el peso de cada encuestado (`weight`), y la TEA se calcula ponderada. Con los pesos sale la misma TEA de España que publica el GEM (6,15 % en 2019, 5,19 % en 2020, 5,52 % en 2021 y 5,96 % en 2022). Guardamos también los `encuestados` de cada grupo, porque con pocos la TEA se mueve mucho: con 111 mujeres jóvenes (Eslovenia, 2020), una sola persona más cambia la TEA casi un punto. Los jóvenes de un sexo van de 104 a 2.849 encuestados por país y año (mediana, unos 215), y en España nunca bajan de 1.490. En el Apartado 6 cada TEA lleva su margen de error |
| **Calidad marcada en origen** | Hay que saber qué valores son poco fiables, sin borrarlos | Eurostat marca cada valor con una bandera (`u` = poco fiable, `b` = ruptura de serie…). La guardamos en las columnas `_fiable` y `nota` |
| **Licencia que deje reutilizar** | Vamos a publicar los datos limpios como tripletas (Apartado 5) | Eurostat es CC BY 4.0 y Wikidata CC0. La del GEM está **por confirmar** (ver más abajo) |
| **Sin datos personales** | RGPD y principios CARE del Tema 4 | El GEM por persona no trae nombres ni nada que identifique a nadie, solo respuestas codificadas y anónimas. El resto son datos agregados por país |
| **Reproducible** | El enunciado pide un repositorio reproducible | Cada fuente se baja con un script o con pasos escritos en su ficha, y se guarda tal cual en `datos/originales/`, sin tocarla |

Estos requisitos son los que después se comprueban con las métricas de los datos del [Apartado 1](apartado-1.md#62-métricas-de-los-datos) (completitud, cobertura, validez, consistencia, fiabilidad y reproducibilidad) y con las tareas de limpieza del Apartado 4.

## 3. Fuentes que analizamos

En la exploración (del 30/10 al 06/11) miramos nueve fuentes públicas y Wikidata. Cada una tiene una **ficha** en [`fichas/`](../fichas/README.md) con qué trae cada fichero, sus años, sus columnas, su licencia y los problemas que vimos al abrirla. Cada fuente la abrimos en Pentaho con un `.ktr` de exploración y comprobamos con `scripts/validar_ktr.py` que Pentaho leía todas las filas (4.879.654 filas en 58 pasos, sin perder ninguna).

| Fuente | Qué aporta | Hasta | Ámbito | Licencia | Decisión |
|---|---|---|---|---|---|
| [GEM](../fichas/gem_aps.md), encuesta a adultos (APS) | Emprendimiento por persona (edad, sexo, estudios, sector) y por país | 2022 por persona, 2025 por país | Mundo | ⚠️ Por confirmar | ✅ **v1**, P1 y P5 |
| [Eurostat](../fichas/eurostat.md) | Autónomos por edad y sexo, riesgo de pobreza por situación laboral, sectores, estudios, demografía de empresas | 2025 | UE y cada país | CC BY 4.0 | ✅ **v1**, P3, P4 y P5 (tres tablas). El resto de tablas, para la v2 |
| [Wikidata](../fichas/wikidata.md) | Códigos de país, nombre en inglés, capital, coordenadas e identificador | Al día | Mundo | CC0 | ✅ **v1**, cruzar fuentes y enriquecer |
| [GEM](../fichas/gem_nes.md), encuesta a expertos (NES) | Cómo ven los expertos la financiación, la formación y las políticas | 2025 | Mundo | ⚠️ Por confirmar | ⏸️ v2 (P8). Falta confirmar la escala de las notas |
| [INE](../fichas/ine.md) | EPA (autónomos por edad), salarios, empresas (DIRCE) | 2026 T3 | Solo España | CC BY 4.0 | ⏸️ v2. No se puede comparar con otros países |
| [Ministerio de Trabajo](../fichas/ministerio_trabajo.md) | Autónomos afiliados por edad y comunidad, cada mes | 09/2026 | Solo España | ⚠️ Por confirmar | ⏸️ v2, si entra la comunidad autónoma |
| [Seguridad Social](../fichas/seguridad_social.md) | Afiliados por comunidad, edad y régimen | 10/2026 | Solo España | ⚠️ Por confirmar | ⏸️ v2, igual que el Ministerio |
| [Banco Mundial](../fichas/banco_mundial.md) | Autónomos, paro joven, PIB per cápita, empresas nuevas | 2025 | Mundo | CC BY 4.0 | ❌ Sin tramo joven para los autónomos. Solo serviría de contexto |
| [OCDE](../fichas/ocde.md) | Altas, bajas y quiebras de empresas | 2025 T2 | OCDE | ⚠️ Por confirmar | ❌ Cuenta empresas, no personas (como la P2) |

Además, tres fuentes se descartaron antes de llegar a tener ficha.

| Fuente | Por qué no entró |
|---|---|
| Indicadores *Doing Business* del Banco Mundial (días y coste de abrir una empresa) | El Banco Mundial cerró ese informe en 2021, y la descarga ya no da un fichero válido |
| Tabla `298` del DIRCE (INE) | Acaba en 2020. La sustituimos por la `73020`, que llega a 2025 |
| Encuesta SAFE del BCE (financiación de las pymes) | Su API devolvía error 503 el 05/11. Queda pendiente de volver a intentarlo para la v2 |

### Por qué estos 10 países

El GEM no pregunta todos los años en todos los países. Nos quedamos con los de la UE que tienen la encuesta por persona los **8 años de 2015 a 2022**, porque sin eso la serie de la TEA tendría huecos. Son España, Alemania, Croacia, Eslovaquia, Eslovenia, Grecia, Luxemburgo, Países Bajos, Polonia y Suecia. A ellos se suma la UE-27, que Eurostat publica como un territorio más.

## 4. Datos ficticios

**No usamos ningún dato ficticio.** Todo lo que hay en el almacén sale de una fuente real, y cuando falta un dato la celda se queda vacía con su motivo explicado en el [diccionario de medidas](../docs/diccionario_medidas.md).

Lo pensamos en un caso concreto. El GEM por persona acaba en 2022, porque se publica con unos tres años de retraso. Se podían inventar los años 2023 a 2025 interpolando, pero la profesora dijo el 30/10 que lo veía difícil y que, si no hay datos recientes, el análisis se reduce a los años que sí los tienen. Así lo hicimos, y la P1 se responde de 2015 a 2022. La TEA que publica el GEM por país llega a 2025, pero es de 18 a 64 años y no solo de jóvenes, así que la usamos para comprobar la nuestra.

## 5. Conjuntos de datos elegidos

Con el análisis anterior, la v1 integra **seis conjuntos de datos** de tres fuentes. Cada uno lo limpia un bloque del Apartado 4.

| Conjunto | Fuente | Qué sacamos | Filas de origen | Filas limpias | Bloque |
|---|---|---|---|---|---|
| GEM APS por persona, 2015-2022 (8 ficheros) | GEM | TEA calculada desde cada encuestado, con sus pesos, y número de encuestados | 1.342.884 | 1.350 (`gem_persona.csv`) | 1 |
| `ilc_iw01` | Eurostat | Riesgo de pobreza de asalariados (`SAL`) y autónomos (`NSAL`) | 47.304 | 1.452 (`pobreza.csv`) | 2 |
| `yth_empl_040` | Eurostat | Autónomos jóvenes (20-29) | 41.259 | 3.267, juntas (`autoempleo.csv`) | 3 |
| `lfsa_egaps` | Eurostat | Ocupados de todas las edades y autónomos de 30 a 64 y de 20 a 64 | 340.086 | | 3 |
| Indicadores del GEM por país, 2001-2025 | GEM | TEA oficial publicada | 1.227 | 108 (`gem_pais.csv`) | 4 |
| Países de Europa | Wikidata | Códigos, capital, coordenadas e identificador | 60 | 11 (`territorio.csv`) | 4 |

Al final se unen en `datos/unificado/emprendimiento.csv`, con 1.089 filas (11 territorios × 11 años × 9 perfiles).

**Dos decisiones de esta selección.**

- **El GEM por persona sale del fichero mundial y no del de la UE.** El mundial tiene los 8 años (el de la UE solo de 2019 a 2022) y ya viene en CSV. En 2020, que está en los dos, da la misma TEA para los 10 países, sin ninguna diferencia. El de la UE se guarda para la v2 porque es el único con el sector (`TEAISIC4_1D`).
- **Los autónomos jóvenes salen de `yth_empl_040` y no de sumar los tramos de `lfsa_egaps`.** Las dos dan el mismo número (63,0 mil mujeres autónomas jóvenes en España en 2024), pero `yth_empl_040` tiene 3 vacíos y la suma de `lfsa_egaps` tendría 43. Es la evidencia de la tarea de redundancia del Apartado 4.

Un ejemplo de lo que dan juntos. En 2024, el 22,7 % de los autónomos jóvenes de España estaba en riesgo de pobreza, frente al 8,3 % de los asalariados jóvenes. En la UE-27 era el 23,9 % frente al 7,4 %. Es justo la pregunta P3, y solo se puede contestar con `ilc_iw01`.

## 6. Cómo cambiaron las preguntas al ver los datos

El enunciado avisa de que puede tocar redefinir las preguntas para ajustarlas a los datos disponibles. Nos pasó seis veces. Todas las decisiones están en [`DECISIONES.md`](../DECISIONES.md).

| Fecha | Antes | Después | Por qué |
|---|---|---|---|
| 06/11 | Periodo de 2019 a 2022 | De 2015 a 2025 | Encontramos el GEM por persona desde 2015, y Eurostat y el GEM por país llegan a 2025. La profesora pidió alargar el análisis con datos reales y no interpolando |
| 06/11 | Ocho preguntas (P1 a P8) | Cuatro en la v1 (P1, P3, P4 y P5) | P2 cuenta empresas, no personas, y no cabe en un hecho donde una fila es un perfil de persona. P6 (sectores) solo tiene datos del GEM de 2020. P7 (estudios) y P8 (financiación) pasan a la v2 |
| 06/11 | Joven sin definir | Joven = 20-29 | Es el único tramo común a las tres fuentes. Las edades reales de cada grupo, en el [diccionario de medidas](../docs/diccionario_medidas.md#edad-real-de-cada-grupo) |
| 27/11 | P1, «¿…que en la UE?» | P1, «¿…que en otros países de la UE?» | El GEM no publica una media europea, así que no hay TEA de la UE-27. Hacer nosotros la media de los 9 países no sería la UE, porque faltan 18 |
| 27/11 | P4 por países y comunidades autónomas | P4 solo por países | Las fuentes con comunidades (INE, Ministerio, Seguridad Social) solo traen España y no se pueden comparar con otros países. Si entra la comunidad como dimensión, será en la v2 y solo para España |
| 07/12 | «¿Le compensa a un joven emprender…?» y P3, «¿Le compensa a un joven ser autónomo?» | «¿Cómo es emprender joven…, qué riesgos tiene y para quién?» y P3, «¿Qué diferencia de riesgo de pobreza hay entre un joven autónomo y uno asalariado?» | Lo vimos con la revisión de la profesora. Con nuestros datos no se puede medir si emprender compensa, porque haría falta saber ingresos, inversión o tiempo de recuperación. Sí se mide cuánto se emprende (P1 y P4), qué riesgo de pobreza tiene ser autónomo (P3) y para quién (P5) |

## 7. Problemas al conseguir los datos

Algunas fuentes no se dejaron bajar a la primera. Lo apuntamos porque explica por qué los scripts de descarga hacen lo que hacen.

| Problema | Qué pasaba | Cómo lo resolvimos |
|---|---|---|
| Eurostat no devolvía las tablas grandes | La API rechaza las consultas de más de 5 millones de filas (error 413) o las deja en cola | Bajar la tabla entera comprimida y recortarla a Europa desde 2015 con `scripts/filtrar_eurostat.py` |
| `bd_size` pesaba 500 MB | Traía los subsectores con 4 dígitos | Quedarnos con las secciones (una letra) y los totales |
| La web del Ministerio fallaba al descargar | Su servidor no envía el certificado intermedio de la FNMT | Bajar ese certificado de la FNMT y añadirlo, sin desactivar la comprobación de seguridad |
| Wikidata daba 26 países de la UE, sin Dinamarca ni Países Bajos y con Reino Unido | La consulta usaba un tipo de entidad mal elegido y contaba pertenencias pasadas | Corregir la consulta. Países Bajos se valida contra la lista oficial (es `Q55` y no `Q29999`, que es el Reino con las islas del Caribe) |
| Cuatro ficheros y los 8 CSV del GEM por persona mundial pasan de 45 MB | GitHub avisa a partir de 50 MB y rechaza a partir de 100 MB | No se suben, y cada uno se vuelve a bajar con su script o con los pasos de su ficha. La lista está en [`fichas/README.md`](../fichas/README.md#ficheros-que-no-están-en-github) |

## Lo que queda abierto

- **La licencia del GEM.** Todavía no hemos podido confirmar con qué licencia se pueden reutilizar sus datos. Hay que hacerlo antes de publicar las tripletas del Apartado 5, igual que las del Ministerio, la Seguridad Social y la OCDE, que no entran en la v1.
- **El enlace exacto del GEM por persona mundial.** Falta confirmar de dónde se bajaron los CSV y si hace falta registrarse, para que cualquiera pueda repetir la descarga.
