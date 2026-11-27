"""Dibuja el esquema conceptual del almacén (Apartado 3) en docs/esquema_conceptual.png.

Hecho en el centro y dimensiones alrededor, con sus atributos y jerarquías,
como en el Taller 1. Uso, desde la raíz del repositorio:
    python3 scripts/esquema_conceptual.py
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HECHO = ("HECHO  EMPRENDIMIENTO",
         "Una fila = un territorio, en un año,\npara un perfil (sexo y grupo de edad)",
         ["tea_calculada           no aditiva",
          "encuestados             aditiva",
          "tea_publicada           no aditiva",
          "autonomos_miles         semiaditiva",
          "ocupados_miles          semiaditiva",
          "tasa_autoempleo         no aditiva (*)",
          "pobreza_autonomos       no aditiva",
          "pobreza_asalariados     no aditiva",
          "",
          "(*) derivada, autónomos ÷ ocupados × 100",
          "",
          "+ una bandera _fiable (si/no) por",
          "  cada medida de Eurostat"])
DIMENSIONES = [
    ("TERRITORIO", (0.02, 0.34), 0.36,
     ["país (código ISO)", "código Eurostat", "nombre GEM, español, inglés",
      "id Wikidata, capital", "latitud, longitud", "es_agregado (si/no)"],
     "Sin jerarquía. UE-27 es un territorio\nagregado, no la suma de los 10 países"),
    ("TIEMPO", (0.71, 0.64), 0.24,
     ["año", "periodo (antes_covid, covid,", "  despues_covid)"],
     "Jerarquía  Año → Periodo"),
    ("PERFIL", (0.71, 0.16), 0.28,
     ["sexo (hombre, mujer, total)", "grupo de edad (joven, adulto, todos)",
      "edad mínima, edad máxima", "nota_edad"],
     "Sin jerarquía. 9 perfiles,\ntotales guardados aparte"),
]

AZUL, GRIS, TINTA = "#dbe8f5", "#f2f2f2", "#1f2a36"
fig, ax = plt.subplots(figsize=(12, 7.2), dpi=150)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

def caja(x, y, w, h, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.012",
                                fc=color, ec=TINTA, lw=1.2))

# hecho
hx, hy, hw, hh = 0.33, 0.16, 0.34, 0.72
caja(hx, hy, hw, hh, AZUL)
ax.text(hx + hw / 2, hy + hh - 0.04, HECHO[0], ha="center", va="top", fontsize=12, weight="bold", color=TINTA)
ax.text(hx + hw / 2, hy + hh - 0.09, HECHO[1], ha="center", va="top", fontsize=8.5, style="italic", color=TINTA)
ax.text(hx + 0.015, hy + hh - 0.20, "MEDIDAS", fontsize=9, weight="bold", color=TINTA, va="top")
ax.text(hx + 0.015, hy + hh - 0.24, "\n".join(HECHO[2]), fontsize=8.5, family="monospace", va="top", color=TINTA, linespacing=1.45)

# dimensiones y sus uniones con el hecho
for nombre, (x, y), h, atributos, jer in DIMENSIONES:
    w = 0.28
    caja(x, y, w, h, GRIS)
    ax.text(x + w / 2, y + h - 0.025, nombre, ha="center", va="top", fontsize=11, weight="bold", color=TINTA)
    ax.text(x + 0.012, y + h - 0.07, "\n".join(atributos), fontsize=8.3, va="top", color=TINTA, linespacing=1.4)
    ax.text(x + w / 2, y + 0.012, jer, ha="center", va="bottom", fontsize=7.8, style="italic", color="#3d5a80")
    borde_x = x + w if x < hx else x
    destino_x = hx if x < hx else hx + hw
    ax.plot([borde_x, destino_x], [y + h / 2, y + h / 2] if hy < y + h / 2 < hy + hh else [y + h / 2, hy + 0.05],
            color=TINTA, lw=1.2)

ax.text(0.5, 0.06, "Esquema conceptual del almacén · 11 territorios × 11 años (2015-2025) × 9 perfiles = 1.089 filas",
        ha="center", fontsize=9, color="#555")
plt.savefig("docs/esquema_conceptual.png", bbox_inches="tight", facecolor="white")
print("docs/esquema_conceptual.png")
