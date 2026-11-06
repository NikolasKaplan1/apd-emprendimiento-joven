#!/usr/bin/env bash
# Descarga del Banco Mundial (WDI) los indicadores del proyecto, en el CSV ancho que da la web
# (un año por columna). Trae todos los países y también agregados como «Euro area».
# Uso: bash scripts/descargar_banco_mundial.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/banco_mundial"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DESTINO"

INDICADORES=(
  IC.BUS.NDNS.ZS     # Empresas nuevas por 1.000 personas de 15 a 64 años
  IC.BUS.NREG        # Empresas nuevas registradas (número)
  SL.EMP.SELF.ZS     # Autónomos (% de los ocupados), estimación de la OIT
  SL.EMP.MPYR.ZS     # Empleadores (% de los ocupados), estimación de la OIT
  SL.UEM.1524.ZS     # Paro de 15 a 24 años (%), estimación de la OIT
  NY.GDP.PCAP.PP.KD  # PIB per cápita en paridad de poder adquisitivo
  FS.AST.PRVT.GD.ZS  # Crédito al sector privado (% del PIB)
)

for ind in "${INDICADORES[@]}"; do
  if ! curl -sfL -m 120 -o "$TMP/$ind.zip" \
      "https://api.worldbank.org/v2/country/all/indicator/$ind?downloadformat=csv" \
      || ! unzip -oq "$TMP/$ind.zip" -d "$TMP/$ind"; then
    echo "ERR $ind"; continue
  fi
  cp "$TMP/$ind"/API_*.csv "$DESTINO/$ind.csv"
  # Los metadatos de países (región y grupo de renta) son iguales en todos los indicadores
  cp "$TMP/$ind"/Metadata_Country_*.csv "$DESTINO/metadatos_paises.csv"
  echo "OK  $ind  $(wc -l < "$DESTINO/$ind.csv") filas"
done
