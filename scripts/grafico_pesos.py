"""Gráficos de los pesos de cada encuestado del bloque 1 (análisis extra de la T6).

Lee los ocho CSV del GEM APS Global por persona (2015-2022) y aplica los mismos filtros
que f1_limpiar_gem_persona.ktr hasta «T2 peso mayor que 0»: los diez países, peso no vacío,
sexo 1 o 2, edad de 18 a 64 y peso mayor que 0. Deben quedar 401.511 personas.

Dibuja dos imágenes:
  - caja por país con todos los años juntos. Los atípicos (en rojo) salen de la regla de
    1,5 × RIC dentro de cada país, con los percentiles de Pentaho (método «exclusive»);
  - peso máximo y peso mediano por año, una línea por país.

Uso, desde la raíz del repositorio:
  python3 scripts/grafico_pesos.py
  python3 scripts/grafico_pesos.py --datos otra/carpeta/con/los/csv
Las imágenes se guardan en pentaho/evidencias/bloque-1_peso_caja.png y _lineas.png.
Necesita pandas y matplotlib.
"""
import argparse, statistics
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parent.parent
PAISES = ["DE", "ES", "GR", "HR", "LU", "NL", "PL", "SE", "SI", "SK"]
FICHEROS = {
    2015: "GEM 2015 APS Global Individial Data.csv",
    2016: "GEM 2016 APS Global - Individual Level Data.csv",
    2017: "GEM 2017 APS Global Individual Level Data_1April2021.csv",
    2018: "GEM 2018 APS Global Individual Level Data.csv",
    2019: "GEM 2019 APS Global Individual Level Data_30Jan2021.csv",
    2020: "GEM 2020 APS Global Individual Level Data_Jan2022.csv",
    2021: "GEM 2021 APS Global Individual Level Data_8Dec2025.csv",
    2022: "2022 GEM APS Global Individual Level_9Feb2023.csv",
}

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("--datos", default="datos/originales/gem_aps_persona_mundo",
               help="carpeta con los ocho CSV del GEM (por defecto la del repositorio)")
args = a.parse_args()
carpeta = Path(args.datos) if Path(args.datos).is_absolute() else R / args.datos

trozos = []
for anio, nombre in FICHEROS.items():
    # Todo como texto, igual que el CSV input de Pentaho, y se convierte después de filtrar
    d = pd.read_csv(carpeta / nombre, usecols=["ctryalp", "gender", "age", "weight"], dtype=str)
    d = d[d["ctryalp"].isin(PAISES)].copy()
    d["anio"] = anio
    trozos.append(d)
    print(f"{anio}: {len(d)} filas de los diez países")
d = pd.concat(trozos, ignore_index=True)
print(f"T1 solo 10 paises: {len(d)}")

d = d[d["weight"].notna() & (d["weight"].str.strip() != "")]
print(f"T2 quitar peso vacio: {len(d)}")
d = d[pd.to_numeric(d["gender"], errors="coerce").isin([1, 2])]
print(f"T2 quitar sexo vacio: {len(d)}")
d["age"] = pd.to_numeric(d["age"], errors="coerce")
d = d[d["age"].between(18, 64)]
print(f"T2 edad de 18 a 64: {len(d)}")
d["weight"] = pd.to_numeric(d["weight"], errors="coerce")
d = d[d["weight"] > 0]
print(f"T2 peso mayor que 0: {len(d)}")

# Atípicos con la regla de 1,5 × RIC dentro de cada país
limites = {}
for p, g in d.groupby("ctryalp"):
    p25, _, p75 = statistics.quantiles(g["weight"], n=4, method="exclusive")
    ric = p75 - p25
    limites[p] = (p25 - 1.5 * ric, p75 + 1.5 * ric, ric)
d["atipico"] = [not limites[p][0] <= w <= limites[p][1] for p, w in zip(d["ctryalp"], d["weight"])]

paises = sorted(d["ctryalp"].unique())
salida = R / "pentaho" / "evidencias"
salida.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(10, 5))
ax.boxplot([d.loc[d["ctryalp"] == p, "weight"] for p in paises], tick_labels=paises,
           whis=(0, 100), showfliers=False)
for i, p in enumerate(paises, start=1):
    fuera = d.loc[(d["ctryalp"] == p) & d["atipico"], "weight"]
    ax.plot([i] * len(fuera), fuera, "o", color="firebrick", markersize=2, alpha=0.4)
ax.set_yscale("log")
ax.set_title("weight · 18-64 años · caja por país con todos los años, en rojo los atípicos de su país")
ax.set_ylabel("peso (escala logarítmica)")
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(salida / "bloque-1_peso_caja.png", dpi=120)

por_anio = d.groupby(["ctryalp", "anio"])["weight"].agg(["max", "median"])
COLORES = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b",
           "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
for ax, col, nombre in [(ax1, "max", "máximo"), (ax2, "median", "mediano")]:
    for i, p in enumerate(paises):
        s = por_anio.loc[p, col]
        ancho = 2.8 if p == "ES" else 1.2  # España más gruesa, como en grafico_caja.py
        ax.plot(s.index, s.values, marker="o", markersize=3, linewidth=ancho, color=COLORES[i], label=p)
    ax.set_title(f"weight · peso {nombre} por año")
    ax.set_ylabel("peso")
    ax.grid(alpha=0.3)
ax2.legend(ncol=5, fontsize=8)
fig.tight_layout()
fig.savefig(salida / "bloque-1_peso_lineas.png", dpi=120)

n_fuera = int(d["atipico"].sum())
maximo = d.loc[d["weight"].idxmax()]
cuota = (d["weight"] / d.groupby(["ctryalp", "anio"])["weight"].transform("sum")).max()
print(f"Atípicos: {n_fuera} de {len(d)} ({n_fuera / len(d):.1%})")
print(f"Pesos de {d['weight'].min():.3f} a {d['weight'].max():.2f} ({maximo['ctryalp']} {maximo['anio']}). "
      f"Mayores de 10: {(d['weight'] > 10).sum()}. Peso máximo dentro de su país y año: {cuota:.2%}")
for p in paises:
    print(f"  {p} límites {limites[p][0]:.3f} y {limites[p][1]:.3f} · RIC {limites[p][2]:.3f}")
print("Guardado pentaho/evidencias/bloque-1_peso_caja.png y _lineas.png")
