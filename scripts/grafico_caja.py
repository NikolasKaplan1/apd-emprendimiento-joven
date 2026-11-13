"""Gráficos de atípicos (tarea T6) para cualquier CSV limpio en formato largo (criterio C11).

Dibuja dos imágenes de un indicador y un perfil:
  - caja por país, con los límites de 1,5 × RIC calculados con todos los países juntos
    (los mismos que marca Pentaho en la nota como «atipico»). Los bigotes de cada caja
    llegan al mínimo y al máximo del país, así que no pinta atípicos por país. Un valor
    solo es atípico si cruza las líneas rojas, igual que en la T6;
  - líneas por año, una por país.
Pentaho no dibuja gráficos de caja, por eso este paso va en Python.

Uso, desde la raíz del repositorio:
  python3 scripts/grafico_caja.py datos/limpios/autoempleo.csv tasa_autoempleo --bloque 3
  python3 scripts/grafico_caja.py datos/limpios/pobreza.csv pobreza_autonomos --bloque 2 --grupo joven
Las imágenes se guardan en pentaho/evidencias/bloque-N_<indicador>_caja.png y _lineas.png.
Necesita matplotlib.
"""
import argparse, csv, statistics
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parent.parent

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("csv", help="CSV limpio en formato largo")
a.add_argument("indicador", help="valor de la columna indicador, por ejemplo tasa_autoempleo")
a.add_argument("--bloque", required=True, help="número del bloque, para el nombre de las imágenes")
a.add_argument("--sexo", default="total", help="hombre, mujer o total (por defecto total)")
a.add_argument("--grupo", default="joven", help="joven, adulto o todos (por defecto joven)")
args = a.parse_args()

serie = defaultdict(dict)  # pais -> {anio: valor}
unidad = ""
with open(R / args.csv if not Path(args.csv).is_absolute() else args.csv, encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if (r["indicador"], r["sexo"], r["grupo_edad"]) == (args.indicador, args.sexo, args.grupo) and r["valor"]:
            serie[r["pais"]][int(r["anio"])] = float(r["valor"])
            unidad = r["unidad"]
if not serie:
    raise SystemExit(f"No hay filas con indicador={args.indicador}, sexo={args.sexo} y grupo_edad={args.grupo}")

todos = [v for p in serie.values() for v in p.values()]
# «exclusive» es el percentil (n + 1) · p, el mismo que el paso Univariate statistics de Pentaho.
# Comprobado en los cuatro bloques, da los mismos P25 y P75 que sus logs de la T6.
p25, _, p75 = statistics.quantiles(todos, n=4, method="exclusive")
ric = p75 - p25
bajo, alto = p25 - 1.5 * ric, p75 + 1.5 * ric
fuera = sorted((p, a, v) for p, s in serie.items() for a, v in s.items() if not bajo <= v <= alto)

paises = sorted(serie, key=lambda p: statistics.median(serie[p].values()))
titulo = f"{args.indicador} · sexo {args.sexo} · {args.grupo}"
salida = R / "pentaho" / "evidencias"
salida.mkdir(parents=True, exist_ok=True)
base = f"bloque-{args.bloque}_{args.indicador}"

fig, ax = plt.subplots(figsize=(10, 5))
ax.boxplot([list(serie[p].values()) for p in paises], tick_labels=paises, whis=(0, 100))
for y, txt in [(bajo, "límite bajo"), (alto, "límite alto")]:
    ax.axhline(y, color="firebrick", linestyle="--", linewidth=1)
    ax.text(len(paises) + 0.45, y, f"{txt} {y:.2f}", color="firebrick", va="bottom", ha="right", fontsize=8)
ax.set_title(f"{titulo} · caja por país, del mínimo al máximo de sus años")
ax.set_ylabel(unidad)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(salida / f"{base}_caja.png", dpi=120)

fig, ax = plt.subplots(figsize=(10, 5))
# 11 colores distintos (la paleta por defecto solo tiene 10 y repetía uno)
COLORES = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b",
           "#e377c2", "#7f7f7f", "#bcbd22", "#17becf", "#000000", "#aec7e8"]
for i, p in enumerate(paises):
    anios = sorted(serie[p])
    ancho = 2.8 if p in ("ES", "EU27") else 1.2  # España y la UE-27 más gruesas
    ax.plot(anios, [serie[p][x] for x in anios], marker="o", markersize=3, linewidth=ancho,
            color=COLORES[i % len(COLORES)], label=p)
ax.set_title(f"{titulo} · por año")
ax.set_ylabel(unidad)
ax.grid(alpha=0.3)
ax.legend(ncol=6, fontsize=8)
fig.tight_layout()
fig.savefig(salida / f"{base}_lineas.png", dpi=120)

print(f"{len(todos)} valores de {len(serie)} países. P25 {p25:.3f} · P75 {p75:.3f} · RIC {ric:.3f}")
print(f"Límites {bajo:.3f} y {alto:.3f}. Fuera de los límites, {len(fuera)}")
for p, a_, v in fuera:
    print(f"  {p} {a_} {v}")
print(f"Guardado {salida.relative_to(R)}/{base}_caja.png y _lineas.png")
