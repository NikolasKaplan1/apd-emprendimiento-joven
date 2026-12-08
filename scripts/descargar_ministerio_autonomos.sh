#!/usr/bin/env bash
# Descarga los Excel mensuales de la «Estadística de personas trabajadoras por cuenta propia
# afiliadas a la Seguridad Social» del Ministerio de Trabajo (todos los que enlaza la web).
# El servidor no envía el certificado intermedio de la FNMT, así que se baja de la propia FNMT
# por https, se comprueba que lo firma la raíz de la FNMT que ya trae el sistema y se añade
# a sus certificados. Cada Excel se baja a un fichero aparte y solo se guarda si llega entero.
# Uso: bash scripts/descargar_ministerio_autonomos.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/ministerio_trabajo"
WEB="https://www.mites.gob.es/es/estadisticas/mercado_trabajo/TAASS/welcome.htm"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DESTINO"

# Certificados raíz del sistema (Debian y Ubuntu, Fedora y similares, macOS y Alpine)
for CA in /etc/ssl/certs/ca-certificates.crt /etc/pki/tls/certs/ca-bundle.crt /etc/ssl/cert.pem; do
  [ -f "$CA" ] && break
done
[ -f "$CA" ] || { echo "No encuentro los certificados raíz del sistema"; exit 1; }

# El intermedio se baja por https y solo se usa si lo firma una raíz en la que el sistema ya confía
curl -sf -m 30 -o "$TMP/accomp.crt" https://www.cert.fnmt.es/certs/ACCOMP.crt
openssl x509 -inform DER -in "$TMP/accomp.crt" -out "$TMP/accomp.pem"
openssl verify -CAfile "$CA" "$TMP/accomp.pem" > /dev/null || { echo "El certificado de la FNMT no es válido"; exit 1; }
cat "$CA" "$TMP/accomp.pem" > "$TMP/bundle.pem"

curl -sf -m 60 --cacert "$TMP/bundle.pem" -o "$TMP/web.htm" "$WEB" || { echo "No se pudo bajar la web del Ministerio"; exit 1; }
urls=$(grep -oE 'https://www\.mites\.gob\.es/estadisticas/AUT/AUT_[0-9]{2}_[0-9]{4}\.xlsx' "$TMP/web.htm" | sort -u || true)
[ -n "$urls" ] || { echo "No encuentro enlaces a los Excel en la web"; exit 1; }

fallos=0
while read -r url; do
  f=$(basename "$url")
  # Se renombra a AUT_AAAA_MM para que el orden alfabético sea el cronológico
  mm=${f:4:2}; aaaa=${f:7:4}
  if curl -sf -m 120 --cacert "$TMP/bundle.pem" -o "$TMP/$f" "$url" && [ "$(head -c 2 "$TMP/$f")" = "PK" ]; then
    mv "$TMP/$f" "$DESTINO/AUT_${aaaa}_${mm}.xlsx"
    echo "OK  AUT_${aaaa}_${mm}.xlsx"
  else
    echo "ERR $f"
    fallos=$((fallos + 1))
  fi
done <<< "$urls"
[ "$fallos" -eq 0 ] || { echo "$fallos ficheros sin descargar"; exit 1; }
