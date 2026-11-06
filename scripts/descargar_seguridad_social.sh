#!/usr/bin/env bash
# Descarga de la Seguridad Social (PXWeb) los afiliados medios mensuales desde 2012.
# Las enlaza datos.gob.es. Vienen en ISO-8859-1, separadas por «;» y en formato ancho.
# Uso: bash scripts/descargar_seguridad_social.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/seguridad_social"
mkdir -p "$DESTINO"
PX="https://w6.seg-social.es/PXWeb/sq"

# Afiliados por comunidad autónoma, tramo de edad y sexo (todos los regímenes)
curl -sfL -m 300 -o "$DESTINO/afiliados_ccaa_edad_sexo.csv" "$PX/31fb6674-d051-4ae1-a0a0-038dcb7350a8"
# Afiliados por comunidad autónoma, régimen (incluye el de autónomos, RETA) y sexo
curl -sfL -m 300 -o "$DESTINO/afiliados_ccaa_regimen_sexo.csv" "$PX/0708f938-0031-438a-8c2d-00fdb99b16a8"
wc -l "$DESTINO"/*.csv
