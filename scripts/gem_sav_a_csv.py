"""Pasa los .sav del GEM a CSV porque los PDF de Pentaho de la asignatura no incluyen ningun paso para SPSS.
No limpia nada: la limpieza se hace despues en Pentaho (Apartado 4).
Uso (desde la raíz del repositorio): python3 scripts/gem_sav_a_csv.py <carpeta_con_sav> datos/originales/gem_aps_persona_ue
Requiere: pip install pyreadstat pandas
"""
import csv, glob, os, sys
import pyreadstat

UE = "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
COLUMNAS = ["ctryalp", "yrsurv", "gender", "age", "age9c", "WEIGHT_L", "GEMEDUC", "GEMWORK3", "GEMHHINC",
            "TEAyy", "OWNMGEyy", "SUSKILyy", "FRFAILyy", "TEAyyTEC", "TEAISIC4_1D", "TEAyyJNW", "TEAyyJ5Y",
            "TEAyyMOT4yes"]
entrada, salida = sys.argv[1], sys.argv[2]
for ruta in sorted(glob.glob(os.path.join(entrada, "*.sav"))):
    # El fichero de 2020 trae los nombres en minusculas: se unifican con los de los otros anios
    _, cabecera = pyreadstat.read_sav(ruta, metadataonly=True)
    reales = {c.lower(): c for c in cabecera.column_names}
    df, meta = pyreadstat.read_sav(ruta, usecols=[reales[c.lower()] for c in COLUMNAS if c.lower() in reales])
    df = df.rename(columns={reales[c.lower()]: c for c in COLUMNAS if c.lower() in reales}).reindex(columns=COLUMNAS)
    df["ctryalp"] = df["ctryalp"].astype(str).str.strip()
    df = df[df["ctryalp"].isin(UE)]
    anio = int(df["yrsurv"].dropna().iloc[0])
    df.to_csv(os.path.join(salida, f"gem_aps_persona_ue_{anio}.csv"), index=False, encoding="utf-8")
    if anio == 2022:
        with open(os.path.join(salida, "diccionario_columnas.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["columna", "descripcion", "codigo", "significado"])
            for col in COLUMNAS:
                desc = dict(zip(meta.column_names, meta.column_labels)).get(col, "")
                codigos = meta.variable_value_labels.get(col, {})
                for cod, sig in (codigos.items() if len(codigos) < 40 else [("", "")]):
                    w.writerow([col, desc, cod, sig])
                if not codigos:
                    w.writerow([col, desc, "", ""])
