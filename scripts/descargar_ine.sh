#!/usr/bin/env bash
# Descarga tablas del INE en su CSV de JAXI (separado por «;», decimales con coma y miles con punto).
# El servidor no envía el certificado intermedio de la FNMT, así que se baja de la propia FNMT
# por https, se comprueba que lo firma la raíz de la FNMT que ya trae el sistema y se añade
# a sus certificados, como en descargar_ministerio_autonomos.sh.
# Cada tabla se baja a un fichero aparte y solo sustituye a la del repositorio si llega entera.
# Uso: bash scripts/descargar_ine.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/ine"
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

TABLAS=(
  "65129 epa_ocupados_situacion_edad"            # EPA. Ocupados por situación profesional, sexo y edad (trimestral)
  "65754 epa_cuenta_propia_domicilio_edad"       # EPA. Autónomos que trabajan desde casa, por edad
  "65755 epa_cuenta_propia_sabado_edad"          # EPA. Autónomos que trabajan en sábado, por edad
  "65756 epa_cuenta_propia_domingo_edad"         # EPA. Autónomos que trabajan en domingo, por edad
  "65758 epa_cuenta_propia_noche_edad"           # EPA. Autónomos que trabajan de noche, por edad
  "65971 epa_jornada_situacion"                  # EPA. Jornada completa o parcial por situación profesional
  "28189 ees_salario_medio_sexo_edad"            # Estructura Salarial. Salario bruto de los asalariados por edad
  "28191 ees_salario_sexo_ccaa"                  # Estructura Salarial. Salario bruto por comunidad autónoma
  "49259 sociedades_mercantiles"                 # Sociedades creadas y capital por provincia y forma jurídica
  "73020 dirce_empresas_ccaa_actividad_estrato"  # DIRCE. Empresas por comunidad, actividad y asalariados
  "302   dirce_empresas_provincia_forma_juridica" # DIRCE. Empresas por provincia y forma jurídica
  "3953  dirce_empresas_antiguedad_estrato"       # DIRCE. Empresas por antigüedad y asalariados
  "30156 dirce_persona_fisica_sexo_estrato"       # DIRCE. Empresas de persona física por sexo
)

fallos=0
for t in "${TABLAS[@]}"; do
  read -r id nombre <<< "$t"
  if curl -sfL -m 300 --cacert "$TMP/bundle.pem" -o "$TMP/$id.csv" "https://www.ine.es/jaxiT3/files/t/csv_bdsc/$id.csv"; then
    mv "$TMP/$id.csv" "$DESTINO/${nombre}_${id}.csv"
    echo "OK  ${nombre}_${id}.csv  $(( $(wc -l < "$DESTINO/${nombre}_${id}.csv") - 1 )) filas sin la cabecera"
  else
    echo "ERR $id"
    fallos=$((fallos + 1))
  fi
done
[ "$fallos" -eq 0 ] || { echo "$fallos tablas sin descargar"; exit 1; }
