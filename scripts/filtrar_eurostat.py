"""Recorta un dataset completo de Eurostat (SDMX-CSV comprimido) a Europa y desde 2015.

Si tiene sector (nace_r2), deja solo las secciones (una letra) y los totales (códigos con guion).

Se usa con las tablas que la API no sirve filtradas por ser demasiado grandes.
Uso: python3 scripts/filtrar_eurostat.py datos/originales/eurostat/bd_size.csv.gz
"""
import csv
import gzip
import sys
from pathlib import Path

PAISES = {
    "EU27_2020", "BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT",
    "CY", "LV", "LT", "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI", "SK", "FI",
    "SE", "NO", "CH", "IS", "UK",
}
DESDE = 2015

origen = Path(sys.argv[1])
destino = origen.with_suffix("")  # quita el .gz
with gzip.open(origen, "rt", encoding="utf-8", newline="") as fin, \
        open(destino, "w", encoding="utf-8", newline="") as fout:
    lector = csv.reader(fin)
    escritor = csv.writer(fout)
    cabecera = next(lector)
    escritor.writerow(cabecera)
    i_geo, i_anio = cabecera.index("geo"), cabecera.index("TIME_PERIOD")
    i_nace = cabecera.index("nace_r2") if "nace_r2" in cabecera else None
    filas = 0
    for fila in lector:
        if i_nace is not None:
            nace = fila[i_nace]
            if not (len(nace) == 1 or "-" in nace):
                continue
        if fila[i_geo] in PAISES and int(fila[i_anio][:4]) >= DESDE:
            escritor.writerow(fila)
            filas += 1
print(f"{destino.name}: {filas} filas")
