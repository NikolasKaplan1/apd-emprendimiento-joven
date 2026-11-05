# GEM · Encuesta a expertos (NES)

El Global Entrepreneurship Monitor pregunta cada año a expertos de cada país cómo ven el entorno para emprender. Se exporta con `scripts/descargar_gem_nes.sh`, que pulsa el mismo botón *Export* de [gemconsortium.org/data/key-nes](https://www.gemconsortium.org/data/key-nes) con todos los países, años e indicadores.

## Ficheros

| Fichero | Qué trae | Periodo |
|---|---|---|
| `gem_nes_expertos_pais.csv` | 12 indicadores por país y año (financiación, políticas, impuestos y burocracia, programas públicos, formación en el colegio y en la universidad o FP, transferencia de I+D, infraestructura, mercado y normas culturales) | 2000-2025, España hasta 2025 |
| `diccionario_indicadores.csv` | Posición de cada columna, su identificador en la web y su descripción | |

**Para qué nos sirve.** Recupera la P8 (financiación y universidad), que se había quitado por falta de datos. Por ejemplo, España 2025 tiene 4,05 en financiación y 2,29 en formación en el colegio.

## Problemas ya vistos (para el Apartado 4)

| Problema | Tarea |
|---|---|
| Las tres primeras columnas (código, país y año) no tienen nombre | Errores |
| Las demás columnas se llaman con frases larguísimas. Se renombran con el diccionario | Transformación |
| ⚠️ Hay que confirmar la escala de las notas en la metodología del GEM antes de comparar años | Validación |
| Países de todo el mundo. Hay que quedarse con Europa | Filtrado |
