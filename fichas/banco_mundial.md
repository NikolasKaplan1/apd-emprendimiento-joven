# Banco Mundial · World Development Indicators

Se descarga con `scripts/descargar_banco_mundial.sh` desde la [API del Banco Mundial](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392). Cada indicador es un CSV con todos los países y un año por columna.

## Ficheros

| Fichero | Qué trae | España, años con dato |
|---|---|---|
| `SL.EMP.SELF.ZS` | Autónomos (% de los ocupados), estimación de la OIT | 1991-2025 |
| `SL.EMP.MPYR.ZS` | Empleadores (% de los ocupados), estimación de la OIT | 1991-2025 |
| `SL.UEM.1524.ZS` | Paro de 15 a 24 años (%), estimación de la OIT | 1991-2025 |
| `IC.BUS.NDNS.ZS` | Empresas nuevas por 1.000 personas de 15 a 64 años | 2006-2024 |
| `IC.BUS.NREG` | Empresas nuevas registradas | 2006-2024 |
| `NY.GDP.PCAP.PP.KD` | PIB per cápita en paridad de poder adquisitivo | 1990-2025 |
| `FS.AST.PRVT.GD.ZS` | Crédito al sector privado (% del PIB) | 2001-2024 |
| `metadatos_paises.csv` | Región y grupo de renta de cada código | |

**Descartados.** Los días y el coste de abrir una empresa salían del informe *Doing Business*, que el Banco Mundial cerró en 2021.

## Problemas ya vistos (para el Apartado 4)

| Problema | Tarea |
|---|---|
| Formato ancho, con un año por columna. Hay que pasarlo a filas (país, año, valor) | Transformación |
| Cuatro líneas de título antes de la cabecera | Errores |
| Agregados como «Euro area» o «Africa Eastern and Southern» mezclados con países. En `metadatos_paises.csv` los agregados no tienen región | Redundancia |
| Códigos ISO de 3 letras (`ESP`), y Eurostat usa 2 (`ES`) | Integración |
| Años recientes vacíos según el indicador | Faltantes |
