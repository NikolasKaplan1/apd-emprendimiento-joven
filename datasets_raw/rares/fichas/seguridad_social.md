# Seguridad Social · Afiliados medios

Son registros de afiliación y no una encuesta. Las tablas las enlaza [datos.gob.es](https://datos.gob.es/es/catalogo/e05072501-afiliados-medios-de-la-seguridad-social-por-sexo-cc-aa-y-regimen) y salen del PXWeb de la Seguridad Social. Se descargan con `scripts/descargar_seguridad_social.sh`.

## Ficheros

| Fichero | Qué trae | Periodo |
|---|---|---|
| `afiliados_ccaa_regimen_sexo.csv` | Afiliados medios por comunidad, régimen (incluido el de autónomos, RETA) y sexo | 2012-01 a 2026-10 |
| `afiliados_ccaa_edad_sexo.csv` | Afiliados medios por comunidad, tramo de edad de 5 años y sexo, todos los regímenes juntos | 2012-01 a 2026-10 |

**Para qué nos sirve.** Es lo más actual que tenemos (octubre de 2026) y añade la comunidad autónoma. ⚠️ No cruza régimen con edad, así que no da autónomos jóvenes. Eso sale de la EPA.

## Problemas ya vistos (para el Apartado 4)

| Problema | Tarea |
|---|---|
| Codificación ISO-8859-1 («Andaluc�a» si se abre como UTF-8) | Errores |
| Dos líneas de título antes de la cabecera | Errores |
| Formato ancho, con una columna por régimen y sexo | Transformación |
| Periodo como `202610` | Transformación de fechas |
| Comunidades con número delante (`1. Andalucía`) y fila `Total Nacional` | Errores y redundancia |
