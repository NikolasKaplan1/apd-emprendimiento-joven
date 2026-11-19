# Evidencias · Alejandro · Diccionario de medidas y carga en MySQL

**Quién lo hace.** Alejandro, a 19/11/2026. Rama propuesta: `f3-carga`.
**Estado.** El diccionario está hecho. La carga (`f3_cargar.ktr`) es un esqueleto sin probar en Spoon, que se cierra el 20/11 con Nikolas.

## 1. Qué hay hecho

| Entregable | Ruta en el repo | Estado |
|---|---|---|
| Diccionario de medidas | `docs/diccionario_medidas.md` | Hecho y contrastado con `emprendimiento.csv` y los CSV de `datos/limpios/` |
| Transformación de carga | `pentaho/f3_cargar.ktr` | Esqueleto. XML válido y estructura comprobada. **No abierto ni ejecutado en Spoon** |

### 1.1 Diccionario de medidas

Se contrastó cada cifra con los CSV. Lo que cambió respecto al primer borrador:

| Cambio | Antes | Ahora | Por qué |
|---|---|---|---|
| Fuente de `ocupados_miles` | `lfsa_egaps` y `yth_empl_040` | Solo `lfsa_egaps` | Las 1.089 filas salen de `lfsa_egaps`. `yth_empl_040` solo aporta autónomos jóvenes |
| `todos` en autoempleo | `[?]` (15-64 o 20-64) | 20-64 | Decisión del 13/11 y valor de `autoempleo.csv` |
| `todos` en pobreza | `[?]` | 18-64 | Valor de `pobreza.csv` |
| Edad en TEA calculada | `[?]` | adulto 30-64, todos 18-64 | Evidencia del bloque 1 (T4) |
| «Hay que unificar el criterio de `todos`» | Pendiente | Decidido el 13/11: no se fuerza, se documenta en `nota_edad` de `perfil.csv` | `lfsa_egaps` no tiene 18-64 y 20-64 es justo joven + adulto |
| Banderas | «`b` y `d` en la nota» | Solo `u` pone `fiable = no`. `b`, `d`, `e`, `bu` y `bd` van en `nota` (staging) | Se vio en `autoempleo.csv` y `pobreza.csv` |
| Pobreza | «Trabajadores con renta por debajo del 60 %» | «% de asalariados ocupados con renta equivalente del hogar por debajo del 60 % de la mediana» | Es una tasa y la renta es la del hogar |
| Estructura | Solo medidas y edades | Añadida la sección de columnas de la tabla | Se pide medida, unidad, fuente y edad real |

Comprobaciones hechas (todas cuadran): celdas con dato de las 8 medidas (675, 675, 726, 632, 1.069, 1.089, 1.069 y 108), 94 vacíos de `pobreza_autonomos` (todos jóvenes y `fiable = no`), 20 vacíos de autónomos (todos de Luxemburgo), `tea_publicada` solo para sexo total y grupo todos, y sin Países Bajos 2024 ni Grecia 2025.

### 1.2 `f3_cargar.ktr`

```mermaid
flowchart LR
  A[4 × CSV largos] --> B[(staging<br>4 tablas)]
  C[territorio, tiempo, perfil] --> D[(almacen<br>3 dimensiones)]
  D --> E[Esperar a las<br>dimensiones]
  F[emprendimiento.csv] --> E --> G[(almacen<br>hecho)]
```

| Pieza | Qué hace | Por qué |
|---|---|---|
| 4 × (*CSV file input* → *Table output*) a `staging` | Copia cada CSV largo tal cual, con sus 11 columnas | Trazabilidad: no se pierde la fuente, el tramo de edad ni las banderas. Se vacía en cada ejecución (`truncate = Y`) |
| 3 × (*CSV file input* → *Table output*) a `almacen` | Carga `territorio.csv`, `tiempo.csv` y `perfil.csv` | Son las dimensiones |
| *Block this step until steps finish* | El hecho espera a que terminen las tres dimensiones | El hecho apunta a ellas, y en una transformación todos los pasos van en paralelo |
| *Table output* del hecho | Carga `emprendimiento.csv` (1.089 filas, 16 columnas) | Es el hecho EMPRENDIMIENTO |
| Dos conexiones MySQL | `mysql_staging` y `mysql_almacen` | Lo pidió la profesora el 23/10 |
| 12 parámetros | `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS` y 8 nombres de tabla (`TBL_…`) | Cambiar un nombre es tocar un solo sitio, y la contraseña no se sube al repositorio |

Los vacíos llegan a MySQL como `NULL`, nunca como 0. Los tipos de los campos son los de `f2_unificar`, que ya están validados.

**Pendiente de verificar:** el XML del paso de bloqueo está escrito de memoria. Si Spoon da error, se borra y se vuelve a poner desde *Flow*, eligiendo las salidas de las tres dimensiones.

**Datos del repo que conviene saber:** `pobreza.csv`, `tiempo.csv` y `perfil.csv` tienen finales de línea CRLF y el resto no. Todas las lecturas usan `format = mixed`, como `f2_unificar`, así que no debería dar problemas.

## 2. Lo que falta para cerrarlo el 20/11 con Nikolas

| # | Tarea | Depende de |
|---|---|---|
| 1 | Nombres de tablas, columnas, tipos y claves, y `sql/crear_staging.sql` y `sql/crear_almacen.sql` (hoy `sql/` está vacío) | Nikolas |
| 2 | Poner los 8 nombres definitivos en *Transformation settings → Parameters* | 1 |
| 3 | Crear las bases `staging` y `almacen` y comprobar que el driver JDBC de MySQL está en la carpeta `lib` de Pentaho | 1 |
| 4 | Si hay claves artificiales, añadir tres *Database lookup* antes de cargar el hecho. Con claves naturales no hace falta | 1 |
| 5 | Decidir cómo se relanza sin duplicar. Las dimensiones van con `truncate = N` porque MySQL no deja vaciar una tabla referenciada. Lo más limpio es ejecutar los `DROP`/`CREATE` desde el job antes de `f3` | 1 |
| 6 | Ejecutar en Spoon y comprobar filas (ver 3) | 2 a 5 |
| 7 | Capturas (*Step metrics* y log) en `pentaho/evidencias/f3/` y texto en `pentaho/evidencias/f3.md` | 6 |
| 8 | Con Rares, añadir al job una *Transformation* con `${DIR_PENTAHO}/f3_cargar.ktr` entre `f2 Unificar` y *Success*, y probar con `kitchen.sh` | 6 |
| 9 | `python3 scripts/validar_ktr.py`: ahora ejecuta también `f3_cargar`, así que necesita MySQL arrancado y con las tablas | 3 |
| 10 | Filas nuevas en `DECISIONES.md`, fila de `f3` en `pentaho/README.md` y quitar el diccionario de los pendientes | 6 |
| 11 | Pull request revisada por otro, con `validar_ktr.py` en TODO CUADRA | 9 |

## 3. Filas que tienen que salir al cargar

| Base | Tabla (nombre provisional) | Filas |
|---|---|---|
| staging | `stg_autoempleo` | 3.267 |
| staging | `stg_gem_pais` | 108 |
| staging | `stg_gem_persona` | 1.350 |
| staging | `stg_pobreza` | 1.452 |
| almacen | `dim_territorio` | 11 |
| almacen | `dim_tiempo` | 11 |
| almacen | `dim_perfil` | 9 |
| almacen | `hecho_emprendimiento` | 1.089 |

## 4. Decisiones para `DECISIONES.md` (con fecha, porqué y quién)

| Fecha | Decisión | Por qué | Quién |
|---|---|---|---|
| 19/11/2026 | Los nombres de las tablas y los datos de la conexión MySQL son parámetros de `f3_cargar.ktr` | Cambiar un nombre es tocar un solo sitio, y la contraseña no se sube al repositorio | Alejandro |
| 19/11/2026 | `staging` y el hecho se vacían en cada ejecución. Las dimensiones no, hasta decidir con Nikolas cómo relanzar | MySQL no deja vaciar una tabla a la que apunta una clave foránea | Alejandro (pendiente de Nikolas) |
| 19/11/2026 | El hecho espera a las tres dimensiones con *Block this step until steps finish* | En una transformación los pasos van en paralelo y el hecho apunta a las dimensiones | Alejandro |
| 19/11/2026 | El diccionario de medidas documenta la edad real de cada grupo y no la unifica | Cumple la decisión del 13/11 sobre `todos` | Alejandro |

## 5. Para la memoria

**A3 · almacén físico (media página)**
- Qué son `staging` y `almacen`, y por qué hay dos: `staging` guarda los cuatro CSV largos tal cual salen de la limpieza (con fuente, tramo de edad y banderas), y `almacen` guarda el hecho ancho listo para analizar. Así se conserva la trazabilidad.
- Tabla resumen de las 8 medidas (unidad, fuente, celdas con dato y motivo de los huecos), con enlace a `docs/diccionario_medidas.md`.
- La edad real de cada grupo según la fuente y por qué `todos` no se unifica.
- Política de calidad: lo poco fiable se marca y no se borra, y lo que falta no se rellena.

**A4 · carga (cuarto de página)**
- Cómo carga `f3_cargar`: dimensiones antes que el hecho, parámetros en vez de valores fijos y `staging` vaciado en cada ejecución.
- Captura del job completo y las filas cargadas en cada tabla (apartado 3).
- Todo se rehace con un solo comando (`kitchen.sh -file=pentaho/cargar_todo.kjb`).

**Limitaciones que conviene escribir**
- La TEA calculada solo llega a 2022.
- 8 TEA no cuadran con la publicada: 7 se explican y Alemania 2019 queda sin explicación.
- Luxemburgo no tiene edad desde 2018, y `ilc_iw01` no tiene grupo adulto.
- EU27 es la media de Eurostat, no la suma de nuestros 10 países.

## 6. Para la defensa

**¿Para qué dos bases de datos?** `staging` es la sala de espera, con los datos tal cual salen de la limpieza y con su fuente. `almacen` es la versión final para analizar. Así no se pierde de dónde sale cada número.

**¿Por qué `todos` son edades distintas según la fuente?** `lfsa_egaps` no tiene 18-64. Con 20-64 se cumple que joven + adulto = todos, y se puede comprobar. Está recogido en `nota_edad` de `perfil.csv` y en el diccionario.

**¿Por qué el hecho se carga el último?** Apunta a las tres dimensiones. En una transformación todos los pasos van en paralelo, así que se usa un paso de bloqueo que espera a que terminen.

**¿Cómo se evita duplicar al relanzar?** `staging` y el hecho se vacían al cargar. Las dimensiones se recrean con los scripts de Nikolas antes de cargar (pendiente de cerrar).

**¿Por qué hay huecos en la tabla?** No son errores. Cada uno tiene su causa en la fuente y se deja vacío: Luxemburgo, la encuesta por persona que acaba en 2022 y el grupo adulto que `ilc_iw01` no tiene.

**¿Por qué los nombres de tabla son parámetros?** Para cambiarlos en un solo sitio y para que la contraseña no esté en el repositorio.
