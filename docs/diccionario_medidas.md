# Diccionario de medidas · hecho EMPRENDIMIENTO

Granularidad: una fila = un territorio × un año × un perfil (sexo + grupo de edad).
Total esperado: 11 territorios × 11 años (2015-2025) × 9 perfiles = 1.089 filas.
Tabla de origen: `datos/unificado/emprendimiento.csv` (1.089 filas, 16 columnas).

Las celdas sin dato se dejan vacías (NULL). Nunca se rellenan con 0 ni con medias.

## Columnas de la tabla

| Tipo | Columnas | Qué son |
|---|---|---|
| Claves (dimensiones) | `pais`, `anio`, `sexo`, `grupo_edad` | Territorio, Tiempo y Perfil. Valores de `sexo`: hombre, mujer, total. Valores de `grupo_edad`: joven, adulto, todos |
| Medidas | las 8 de la tabla siguiente | Los números del hecho |
| Fiabilidad | `autonomos_miles_fiable`, `ocupados_miles_fiable`, `pobreza_asalariados_fiable`, `pobreza_autonomos_fiable` | `si` / `no`. Solo las 4 medidas de Eurostat llevan columna `_fiable` |

## Medidas

| Medida | Qué mide | Unidad | Fuente | Bloque | Celdas con dato (de 1.089) | Motivo de los huecos |
|---|---|---|---|---|---|---|
| `tea_calculada` | TEA calculada por nosotros desde cada persona encuestada, ponderada: Σ(peso × TEA) ÷ Σ(peso) × 100 | % de adultos | GEM, microdatos por persona | 1 · Germán | 675 | Encuesta por persona solo hasta 2022; no hay EU27; Luxemburgo sin edad desde 2018 |
| `encuestados` | Número de personas encuestadas (con peso, sexo y edad válidos) detrás de cada TEA calculada | personas | GEM, microdatos por persona | 1 · Germán | 675 | Los mismos que `tea_calculada` |
| `pobreza_asalariados` | % de asalariados ocupados cuya renta equivalente del hogar está por debajo del 60 % de la mediana de su país | % | Eurostat `ilc_iw01` | 2 · Nikolas | 726 | `ilc_iw01` no tiene el grupo adulto (30-64) |
| `pobreza_autonomos` | Lo mismo para autónomos | % | Eurostat `ilc_iw01` | 2 · Nikolas | 632 | Sin grupo adulto y 94 valores que Eurostat no publica |
| `autonomos_miles` | Número de autónomos | miles de personas | Eurostat `yth_empl_040` (joven) y `lfsa_egaps` (adulto y todos) | 3 · Rares | 1.069 | 20 valores que Eurostat no publica (Luxemburgo) |
| `ocupados_miles` | Número de personas ocupadas | miles de personas | Eurostat `lfsa_egaps` | 3 · Rares | 1.089 | — |
| `tasa_autoempleo` | Autónomos ÷ ocupados × 100, redondeada a 2 decimales | % | Derivada de las dos anteriores | 3 · Rares | 1.069 | Los mismos que `autonomos_miles` |
| `tea_publicada` | TEA oficial publicada por el GEM | % (un decimal) | GEM, indicadores por país (`gem_indicadores_2001_2025.csv`) | 4 · Alejandro | 108 | Solo existe para sexo total y grupo todos; no hay Países Bajos 2024 ni Grecia 2025 |

## Edad real de cada grupo

El hecho solo guarda `grupo_edad`. El tramo real depende de la fuente (columna `tramo_edad` de los CSV largos, que se cargan en `staging`).

| Grupo | Autoempleo (Eurostat) | Pobreza (`ilc_iw01`) | TEA calculada (GEM persona) | TEA publicada (GEM país) |
|---|---|---|---|---|
| joven | 20-29 | 20-29 | 20-29 | no existe |
| adulto | 30-64 | no existe | 30-64 | no existe |
| todos | 20-64 | 18-64 | 18-64 | 18-64 |

`todos` no significa lo mismo en todas las fuentes. Se decidió el 13/11 (`DECISIONES.md`) no forzarlo y dejarlo documentado: `lfsa_egaps` no tiene 18-64, y 20-64 es justo joven + adulto, lo que permite comprobar que las partes dan el total. La columna `nota_edad` de `datos/limpios/perfil.csv` lo recoge.

Consecuencia al leer los datos: en autoempleo, joven + adulto = todos. En el GEM por persona no, porque `todos` (18-64) incluye a las personas de 18 y 19 años, que no están en joven (20-29) ni en adulto (30-64).

## Banderas de fiabilidad

Columnas `*_fiable` con valores `si` / `no`. Solo la bandera `u` de Eurostat (poco fiable) pone `no`, y el dato no se borra, se marca.

- `tasa_autoempleo` no tiene columna propia: no es fiable si no lo es `autonomos_miles` o `ocupados_miles`.
- Las banderas `b` (ruptura de serie), `d` (definición distinta), `e` (estimado) y sus combinaciones (`bu`, `bd`) se guardan en la columna `nota` de los CSV largos, que se cargan en `staging`. La tabla ancha del almacén no lleva `nota`.
- En `pobreza_autonomos` hay 726 valores de `_fiable` y 632 de medida: los 94 que faltan son `no` y sin valor.
- El GEM no lleva columnas `_fiable` en la tabla ancha (en los CSV largos es siempre `si`).

## Reglas de lectura

- Las tasas no se suman entre perfiles. Por eso `total` y `todos` se guardan ya calculados.
- `tea_calculada` y `tea_publicada` no son la misma medida: la primera es nuestra, persona a persona, y la segunda es la oficial. Cuadran en 67 de 75 país-año con margen de una décima, y en 74 de 75 si se cuentan los encuestados sin edad, como hace el GEM. Alemania 2019 queda sin explicación.
- EU27 es la media que calcula Eurostat, no la suma de nuestros 10 países. En Territorio va con código Eurostat `EU27_2020`, sin coordenadas y con `es_agregado` = `si`.
