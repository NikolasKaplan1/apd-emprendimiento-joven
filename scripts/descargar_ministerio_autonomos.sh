#!/usr/bin/env bash
# Descarga los Excel mensuales de la «Estadística de personas trabajadoras por cuenta propia
# afiliadas a la Seguridad Social» del Ministerio de Trabajo (todos los que enlaza la web).
# El servidor no envía el certificado intermedio de la FNMT, así que se baja de la propia FNMT
# y se añade a los certificados del sistema. La verificación TLS sigue activa.
# Uso: bash scripts/descargar_ministerio_autonomos.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/ministerio_trabajo"
WEB="https://www.mites.gob.es/es/estadisticas/mercado_trabajo/TAASS/welcome.htm"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DESTINO"

curl -sf -m 30 -o "$TMP/accomp.crt" http://www.cert.fnmt.es/certs/ACCOMP.crt
openssl x509 -inform DER -in "$TMP/accomp.crt" -out "$TMP/accomp.pem"
cat /etc/ssl/certs/ca-certificates.crt "$TMP/accomp.pem" > "$TMP/bundle.pem"

curl -sf -m 60 --cacert "$TMP/bundle.pem" -o "$TMP/web.htm" "$WEB"
grep -oE 'https://www\.mites\.gob\.es/estadisticas/AUT/AUT_[0-9]{2}_[0-9]{4}\.xlsx' "$TMP/web.htm" | sort -u |
while read -r url; do
  f=$(basename "$url")
  # Se renombra a AUT_AAAA_MM para que el orden alfabético sea el cronológico
  mm=${f:4:2}; aaaa=${f:7:4}
  curl -sf -m 120 --cacert "$TMP/bundle.pem" -o "$DESTINO/AUT_${aaaa}_${mm}.xlsx" "$url" && echo "OK  AUT_${aaaa}_${mm}.xlsx"
done
