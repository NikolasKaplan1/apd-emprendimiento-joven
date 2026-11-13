"""Explica por qué la TEA calculada no cuadra con la publicada en 8 país-año (T7 de f2_unificar).

Recalcula la TEA de «total, todos» de cada país y año desde los CSV del GEM por persona
de dos maneras y la compara con la que publica el GEM (datos/limpios/gem_pais.csv).
  - Nuestra regla, la de f1_limpiar_gem_persona. Peso y sexo presentes y edad de 18 a 64.
  - La misma regla, pero contando también a las personas sin edad.
No forma parte del flujo ETL, que va entero en Pentaho. Es una comprobación, como
validar_ktr.py. Se hace en Python porque hay que leer otra vez los ocho CSV del GEM
(1,3 millones de filas, con las columnas en otra posición cada año) solo para analizar
por qué una validación no cuadra.

Uso, desde la raíz del repositorio (necesita los CSV de datos/originales/gem_aps_persona_mundo/):
  python3 scripts/explicar_tea.py
"""
import csv
from collections import defaultdict
from pathlib import Path

R = Path(__file__).resolve().parent.parent
GEM = R / "datos" / "originales" / "gem_aps_persona_mundo"
PAISES = {"ES", "DE", "NL", "PL", "SE", "SK", "SI", "HR", "GR", "LU"}

publicada = {}
with open(R / "datos" / "limpios" / "gem_pais.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        publicada[(r["pais"], int(r["anio"]))] = float(r["valor"])


def num(x):
    try:
        return float(x)
    except ValueError:
        return None


# (pais, anio) -> {"nuestra": [suma peso × tea, suma peso], "con_sin_edad": [...], "sin_edad": n}
acum = defaultdict(lambda: {"nuestra": [0.0, 0.0], "con_sin_edad": [0.0, 0.0], "sin_edad": 0})
for fichero in sorted(GEM.glob("*.csv")):
    with open(fichero, encoding="utf-8", newline="") as f:
        lector = csv.reader(f)
        cab = {c.lower(): i for i, c in enumerate(next(lector))}
        i_tea = cab.get("teayy", cab.get("tea18"))
        i_p, i_a, i_s, i_e, i_w = (cab[c] for c in ("ctryalp", "yrsurv", "gender", "age", "weight"))
        for fila in lector:
            if fila[i_p] not in PAISES:
                continue
            peso, tea, edad = num(fila[i_w]), num(fila[i_tea]), num(fila[i_e])
            if peso is None or tea is None or num(fila[i_s]) not in (1.0, 2.0):
                continue
            a = acum[(fila[i_p], int(float(fila[i_a])))]
            if edad is None:
                a["sin_edad"] += 1
            elif not 18 <= edad <= 64:
                continue
            claves = ["con_sin_edad"] if edad is None else ["nuestra", "con_sin_edad"]
            for k in claves:
                a[k][0] += peso * tea
                a[k][1] += peso


def tasa(par):
    return round(par[0] / par[1] * 100, 2) if par[1] else None


print("pais anio publicada nuestra dif sin_edad con_sin_edad dif")
cuadran = {"nuestra": 0, "con_sin_edad": 0}
total = 0
for (p, y), a in sorted(acum.items()):
    if (p, y) not in publicada or tasa(a["nuestra"]) is None:
        continue
    total += 1
    pub, nuestra, otra = publicada[(p, y)], tasa(a["nuestra"]), tasa(a["con_sin_edad"])
    cuadran["nuestra"] += abs(nuestra - pub) < 0.1
    cuadran["con_sin_edad"] += abs(otra - pub) < 0.1
    if abs(nuestra - pub) >= 0.1:
        print(f"{p} {y} {pub} {nuestra} {nuestra - pub:+.2f} {a['sin_edad']} {otra} {otra - pub:+.2f}")
print(f"Cuadran a menos de una décima, de {total}. Nuestra regla {cuadran['nuestra']}. "
      f"Contando a los que no tienen edad {cuadran['con_sin_edad']}")
