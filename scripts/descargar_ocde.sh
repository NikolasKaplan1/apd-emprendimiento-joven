#!/usr/bin/env bash
# Descarga de la OCDE los indicadores rápidos de emprendimiento (Timely Indicators of
# Entrepreneurship, DSD_TIE@DF_TIE): altas, bajas y quiebras de empresas, mensuales o trimestrales.
# Se queda con los datos nacionales de países europeos desde 2015.
# Uso: bash scripts/descargar_ocde.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/ocde"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DESTINO"

curl -sfL -m 600 -o "$TMP/tie.csv" \
  "https://sdmx.oecd.org/public/rest/data/OECD.SDD.TPS,DSD_TIE@DF_TIE,/all?startPeriod=2015&dimensionAtObservation=AllDimensions&format=csvfilewithlabels"

python3 -I - "$TMP/tie.csv" "$DESTINO/tie_altas_bajas_quiebras.csv" <<'PY'
import csv, sys
EUROPA = {"AUT", "BEL", "BGR", "HRV", "CYP", "CZE", "DNK", "EST", "FIN", "FRA", "DEU", "GRC",
          "HUN", "IRL", "ITA", "LVA", "LTU", "LUX", "MLT", "NLD", "POL", "PRT", "ROU", "SVK",
          "SVN", "ESP", "SWE", "NOR", "CHE", "ISL", "GBR", "EU27_2020"}
with open(sys.argv[1], encoding="utf-8", newline="") as fin, \
        open(sys.argv[2], "w", encoding="utf-8", newline="") as fout:
    lector, escritor = csv.reader(fin), csv.writer(fout)
    cab = next(lector); escritor.writerow(cab)
    i = cab.index("REF_AREA"); n = 0
    for fila in lector:
        if fila[i] in EUROPA:
            escritor.writerow(fila); n += 1
print(f"OK tie_altas_bajas_quiebras.csv {n} filas")
PY
