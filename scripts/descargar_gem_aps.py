"""Descarga la encuesta a adultos del GEM por persona (APS, 2015 a 2022) y la deja en CSV.

El GEM publica cada año en https://www.gemconsortium.org/data/sets?id=aps como un zip con un
.sav de SPSS, sin registro. Pentaho no lee .sav, así que cada uno se pasa a CSV tal cual, sin
limpiar nada (la limpieza es el bloque 1 en Pentaho). Los CSV salen idénticos, byte a byte, a
los que usamos en el trabajo (comprobado el 07/12/2026), con el nombre que busca
pentaho/f1_limpiar_gem_persona.ktr.

Uso, desde la raíz del repositorio (unos 200 MB de descarga y unos 7 minutos):
    python3 scripts/descargar_gem_aps.py
Requiere pandas y pyreadstat (requirements.txt).
"""
import os, sys, tempfile, urllib.request, zipfile
from pathlib import Path

import pyreadstat

# Año → número de fichero en la web del GEM (botón «Download» de cada año)
FICHEROS = {2015: 49815, 2016: 50016, 2017: 50215, 2018: 50444,
            2019: 50676, 2020: 50903, 2021: 51144, 2022: 51376}
URL = "https://www.gemconsortium.org/file/open?fileId={}"
DESTINO = Path(__file__).resolve().parent.parent / "datos" / "originales" / "gem_aps_persona_mundo"

def bajar_anio(anio, fichero, tmp):
    zip_ruta = os.path.join(tmp, f"{anio}.zip")
    peticion = urllib.request.Request(URL.format(fichero), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(peticion, timeout=300) as r, open(zip_ruta, "wb") as f:
        f.write(r.read())
    with zipfile.ZipFile(zip_ruta) as z:
        # El zip de 2022 trae también una carpeta __MACOSX que no sirve
        savs = [n for n in z.namelist() if n.lower().endswith(".sav") and not n.startswith("__MACOSX")]
        if not savs:
            raise ValueError("el zip no trae ningún .sav")
        sav = savs[0]
        z.extract(sav, tmp)
    sav_ruta = os.path.join(tmp, sav)
    try:
        df, _ = pyreadstat.read_sav(sav_ruta)
    except pyreadstat.ReadstatError:
        # El .sav de 2018 trae textos en latin1 y no se puede leer con la codificación que declara
        df, _ = pyreadstat.read_sav(sav_ruta, encoding="latin1")
    # Se escribe aparte y se renombra al final, para que un corte no deje un CSV a medias
    csv = DESTINO / (Path(sav).stem + ".csv")
    parcial = csv.with_suffix(".csv.parcial")
    df.to_csv(parcial, index=False)
    parcial.replace(csv)
    os.remove(sav_ruta)
    os.remove(zip_ruta)
    print(f"OK  {anio}  {csv.name}  {len(df)} filas", flush=True)


DESTINO.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    for anio, fichero in FICHEROS.items():
        try:
            bajar_anio(anio, fichero, tmp)
        except Exception as e:
            sys.exit(f"ERR {anio}: {e}")
