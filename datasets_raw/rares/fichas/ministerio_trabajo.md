# Ministerio de Trabajo · Estadística de autónomos afiliados

*Estadística de personas trabajadoras por cuenta propia afiliadas a la Seguridad Social*. Es la fuente oficial de autónomos en España, con un Excel cada mes. Está en la [web del Ministerio](https://www.mites.gob.es/es/estadisticas/mercado_trabajo/TAASS/welcome.htm) y se descarga con `scripts/descargar_ministerio_autonomos.sh`.

## Ficheros

`ministerio_trabajo/AUT_AAAA_MM.xlsx` son 33 Excel, de enero de 2024 a septiembre de 2026, renombrados para que salgan en orden. Cada uno tiene unas 30 hojas.

| Hoja | Qué trae | Para qué nos sirve |
|---|---|---|
| `AUT-9` | Autónomos **por edad** (16-25, 26-35…) cruzados con régimen, colectivo, sexo, nacionalidad, sector, antigüedad, base de cotización y asalariados | Autónomos jóvenes en España (P4), con el último dato de septiembre de 2026 |
| `AUT-6_2` | Autónomos personas físicas por **comunidad autónoma**, con las variables principales | Dimensión territorio dentro de España |
| `AUT-6_4` | Lo mismo por provincia | Más detalle territorial |
| `AUT-12` | Autónomos por **antigüedad** (menos de 6 meses, de 6 a 12…) | Supervivencia (P2) |
| `AUT-16` | **Altas y bajas** de autónomos | Cuántos empiezan y cuántos lo dejan |
| `AUT-11` | Autónomos por **base de cotización** | Lo que cotizan, como aproximación a lo que ganan (P3) |
| `AUT-7` | Autónomos por cada 1.000 habitantes de 16 a 64 años, por comunidad | Tasa ya calculada, que sirve para validar |

**Primeros números.** En septiembre de 2026 había 3.505.556 autónomos, de los que 120.029 tenían de 16 a 25 años (10.919 más que un año antes).

## Problemas ya vistos (para el Apartado 4)

| Problema | Tarea |
|---|---|
| Cabecera en varias filas (título, mes, grupo de edad y tipo de valor) | Transformación |
| Columnas de valor absoluto y de variación anual intercaladas | Redundancia |
| Varias tablas en una misma hoja (régimen, colectivo, sexo…) | Transformación |
| El mes solo aparece en el título de la hoja | Transformación de fechas |
| Desde 2026 usa la CNAE 2025 en vez de la CNAE 2009 (lo avisa la hoja «Nota Informativa») | Integración |
| El servidor no envía el certificado intermedio y `curl` falla. El script lo baja de la FNMT | Adquisición |
