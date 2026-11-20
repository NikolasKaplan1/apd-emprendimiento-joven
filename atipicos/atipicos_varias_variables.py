"""
atipicos_varias_variables.py  (Germán · puntos 7 y 8)

Detección de atípicos multivariantes con Isolation Forest, LOF y DBSCAN.

Unidad de análisis: una fila por país y año.
Variables: tea_calculada, tasa_autoempleo, pobreza_autonomos
Filtro:    sexo = total, grupo_edad = joven, años 2015-2022
Escalado:  Z-score (StandardScaler)

Uso (desde la raíz del proyecto):
    python scripts/atipicos_varias_variables.py

Salidas:
    graficos/atipicos_*.png
    resultados/atipicos_varias_variables.csv   (todas las filas + marcas de cada método)
    resultados/atipicos_para_clasificar.csv    (solo los marcados, para la tabla por tipo)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor, NearestNeighbors
from sklearn.preprocessing import StandardScaler

# ----------------------------------------------------------------------------
# 1. PARÁMETROS  (cámbialos aquí por los de clase si son distintos)
# ----------------------------------------------------------------------------
RUTA_CSV = Path("emprendimiento.csv")
DIR_GRAFICOS = Path("graficos")
DIR_RESULTADOS = Path("resultados")

VARIABLES = ["tea_calculada", "tasa_autoempleo", "pobreza_autonomos"]
ANIO_MIN, ANIO_MAX = 2015, 2022

SEMILLA = 42

# Isolation Forest
IF_N_ESTIMATORS = 100
IF_CONTAMINATION = 0.05

# LOF
LOF_N_NEIGHBORS = 10
LOF_CONTAMINATION = 0.05

# DBSCAN (ruido = etiqueta -1)
DBSCAN_EPS = 1.15
DBSCAN_MIN_SAMPLES = 5

# ----------------------------------------------------------------------------
# 2. CARGA Y FILTRADO
# ----------------------------------------------------------------------------
DIR_GRAFICOS.mkdir(parents=True, exist_ok=True)
DIR_RESULTADOS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RUTA_CSV)

sub = df[
    (df["sexo"] == "total")
    & (df["grupo_edad"] == "joven")
    & (df["anio"].between(ANIO_MIN, ANIO_MAX))
].copy()

n_inicial = len(sub)

# Los tres algoritmos no admiten NaN: nos quedamos con las filas completas.
# (EU27 no tiene tea_calculada, y LU casi no tiene pobreza_autonomos)
faltan = sub[sub[VARIABLES].isna().any(axis=1)][["pais", "anio"] + VARIABLES]
sub = sub.dropna(subset=VARIABLES).reset_index(drop=True)

print(f"Filas joven/total {ANIO_MIN}-{ANIO_MAX}: {n_inicial}")
print(f"Filas excluidas por NaN en alguna variable: {len(faltan)}")
print(faltan.groupby("pais").size().to_string())
print(f"Filas usadas en el análisis: {len(sub)} ({sub['pais'].nunique()} países)\n")

# ----------------------------------------------------------------------------
# 3. ESCALADO Z-SCORE
# ----------------------------------------------------------------------------
scaler = StandardScaler()
X = scaler.fit_transform(sub[VARIABLES])
Z = pd.DataFrame(X, columns=[f"z_{v}" for v in VARIABLES])
sub = pd.concat([sub, Z], axis=1)

# ----------------------------------------------------------------------------
# 4. ISOLATION FOREST
# ----------------------------------------------------------------------------
iso = IsolationForest(
    n_estimators=IF_N_ESTIMATORS,
    contamination=IF_CONTAMINATION,
    random_state=SEMILLA,
)
sub["if_pred"] = iso.fit_predict(X)              # -1 = atípico
sub["if_score"] = -iso.score_samples(X)          # más alto = más anómalo
sub["if_atipico"] = sub["if_pred"] == -1

# ----------------------------------------------------------------------------
# 5. LOF
# ----------------------------------------------------------------------------
lof = LocalOutlierFactor(
    n_neighbors=LOF_N_NEIGHBORS,
    contamination=LOF_CONTAMINATION,
)
sub["lof_pred"] = lof.fit_predict(X)             # -1 = atípico
sub["lof_score"] = -lof.negative_outlier_factor_ # >1 = menos denso que sus vecinos
sub["lof_atipico"] = sub["lof_pred"] == -1

# ----------------------------------------------------------------------------
# 6. DBSCAN
# ----------------------------------------------------------------------------
db = DBSCAN(eps=DBSCAN_EPS, min_samples=DBSCAN_MIN_SAMPLES)
sub["dbscan_cluster"] = db.fit_predict(X)
sub["dbscan_atipico"] = sub["dbscan_cluster"] == -1

# ----------------------------------------------------------------------------
# 7. RESUMEN Y CONSENSO
# ----------------------------------------------------------------------------
sub["n_metodos"] = sub[["if_atipico", "lof_atipico", "dbscan_atipico"]].sum(axis=1)
sub["etiqueta"] = sub["pais"] + " " + sub["anio"].astype(str)

print("=== Atípicos por método ===")
print(f"Isolation Forest (contamination={IF_CONTAMINATION}): {sub['if_atipico'].sum()}")
print(f"LOF (k={LOF_N_NEIGHBORS}, contamination={LOF_CONTAMINATION}): {sub['lof_atipico'].sum()}")
print(f"DBSCAN (eps={DBSCAN_EPS}, min_samples={DBSCAN_MIN_SAMPLES}): {sub['dbscan_atipico'].sum()}")
n_clusters = len(set(sub["dbscan_cluster"])) - (1 if -1 in set(sub["dbscan_cluster"]) else 0)
print(f"   -> clusters encontrados por DBSCAN: {n_clusters}\n")

cols_tabla = [
    "etiqueta", "tea_calculada", "tasa_autoempleo", "pobreza_autonomos",
    "if_score", "lof_score", "dbscan_cluster", "n_metodos",
    "if_atipico", "lof_atipico", "dbscan_atipico",
    "encuestados", "pobreza_autonomos_fiable",
]
marcados = sub[sub["n_metodos"] > 0].sort_values(
    ["n_metodos", "if_score"], ascending=False
)
print("=== Observaciones marcadas por al menos un método ===")
print(marcados[cols_tabla].round(2).to_string(index=False))

sub.to_csv(DIR_RESULTADOS / "atipicos_varias_variables.csv", index=False)

# Plantilla para rellenar la tabla de la memoria (columnas tipo/explicación vacías)
plantilla = marcados[cols_tabla].round(2).copy()
plantilla["tipo"] = ""
plantilla["explicacion"] = ""
plantilla.to_csv(DIR_RESULTADOS / "atipicos_para_clasificar.csv", index=False)

# ----------------------------------------------------------------------------
# 8. GRÁFICOS
# ----------------------------------------------------------------------------
plt.rcParams.update({"figure.dpi": 110, "font.size": 9})
COL_NORMAL, COL_ATIP = "#9aa5b1", "#d62728"
nombres = {
    "tea_calculada": "TEA calculada (%)",
    "tasa_autoempleo": "Tasa de autoempleo (%)",
    "pobreza_autonomos": "Pobreza autónomos (%)",
}


def anotar(ax, datos, xcol, ycol):
    for _, r in datos.iterrows():
        ax.annotate(r["etiqueta"], (r[xcol], r[ycol]), fontsize=7,
                    xytext=(3, 3), textcoords="offset points")


# 8.1 Matriz de dispersión de las 3 variables, marcando atípicos por consenso
pares = [(0, 1), (0, 2), (1, 2)]
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
for ax, (i, j) in zip(axes, pares):
    xv, yv = VARIABLES[i], VARIABLES[j]
    norm = sub[sub["n_metodos"] == 0]
    ax.scatter(norm[xv], norm[yv], c=COL_NORMAL, s=28, label="Sin marcar")
    for n, col, mk in [(1, "#ff9f1c", "o"), (2, "#e4572e", "s"), (3, "#7b0000", "D")]:
        g = sub[sub["n_metodos"] == n]
        if len(g):
            ax.scatter(g[xv], g[yv], c=col, s=60, marker=mk, edgecolor="k",
                       label=f"Marcado por {n} método(s)")
    anotar(ax, sub[sub["n_metodos"] >= 2], xv, yv)
    ax.set_xlabel(nombres[xv])
    ax.set_ylabel(nombres[yv])
axes[0].legend(fontsize=7, loc="best")
fig.suptitle("Atípicos multivariantes: jóvenes, sexo total, 2015-2022 (una fila por país y año)")
fig.tight_layout()
fig.savefig(DIR_GRAFICOS / "atipicos_dispersion_consenso.png")
plt.close(fig)

# 8.2 Proyección PCA a 2D con el resultado de cada método
pca = PCA(n_components=2, random_state=SEMILLA)
P = pca.fit_transform(X)
sub["pc1"], sub["pc2"] = P[:, 0], P[:, 1]
var = pca.explained_variance_ratio_ * 100

fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharex=True, sharey=True)
for ax, (col, titulo) in zip(
    axes,
    [("if_atipico", "Isolation Forest"), ("lof_atipico", "LOF"),
     ("dbscan_atipico", "DBSCAN (ruido)")],
):
    ok, at = sub[~sub[col]], sub[sub[col]]
    ax.scatter(ok["pc1"], ok["pc2"], c=COL_NORMAL, s=28)
    ax.scatter(at["pc1"], at["pc2"], c=COL_ATIP, s=60, edgecolor="k")
    anotar(ax, at, "pc1", "pc2")
    ax.set_title(f"{titulo}: {len(at)} atípicos")
    ax.set_xlabel(f"PC1 ({var[0]:.0f}% var.)")
axes[0].set_ylabel(f"PC2 ({var[1]:.0f}% var.)")
fig.suptitle("Los tres métodos sobre la proyección PCA de las variables escaladas")
fig.tight_layout()
fig.savefig(DIR_GRAFICOS / "atipicos_pca_metodos.png")
plt.close(fig)

# 8.3 Gráfico k-distancia (para justificar eps de DBSCAN)
k = DBSCAN_MIN_SAMPLES
nn = NearestNeighbors(n_neighbors=k).fit(X)
dist, _ = nn.kneighbors(X)
kdist = np.sort(dist[:, -1])
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(kdist, marker=".")
ax.axhline(DBSCAN_EPS, color="r", ls="--", label=f"eps = {DBSCAN_EPS}")
ax.set_xlabel("Observaciones ordenadas")
ax.set_ylabel(f"Distancia al vecino nº {k}")
ax.set_title("Gráfico k-distancia (DBSCAN)")
ax.legend()
fig.tight_layout()
fig.savefig(DIR_GRAFICOS / "atipicos_dbscan_kdistancia.png")
plt.close(fig)

# 8.4 Puntuaciones de Isolation Forest y LOF (top 15 de cada uno)
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, col, titulo, flag in [
    (axes[0], "if_score", "Isolation Forest (más alto = más anómalo)", "if_atipico"),
    (axes[1], "lof_score", "LOF (>1 = menos denso que sus vecinos)", "lof_atipico"),
]:
    top = sub.sort_values(col, ascending=False).head(15).iloc[::-1]
    colores = [COL_ATIP if f else COL_NORMAL for f in top[flag]]
    ax.barh(top["etiqueta"], top[col], color=colores)
    ax.set_title(titulo)
axes[1].axvline(1, color="k", ls=":")
fig.suptitle("Las 15 observaciones con mayor puntuación (rojo = marcada como atípica)")
fig.tight_layout()
fig.savefig(DIR_GRAFICOS / "atipicos_puntuaciones.png")
plt.close(fig)

# 8.5 Mapa de calor país × año con el nº de métodos que marcan cada observación
piv = sub.pivot(index="pais", columns="anio", values="n_metodos")
fig, ax = plt.subplots(figsize=(8, 4.2))
im = ax.imshow(piv.values, cmap="Reds", vmin=0, vmax=3, aspect="auto")
ax.set_xticks(range(len(piv.columns)), piv.columns)
ax.set_yticks(range(len(piv.index)), piv.index)
for a in range(piv.shape[0]):
    for b in range(piv.shape[1]):
        v = piv.values[a, b]
        ax.text(b, a, "" if np.isnan(v) else int(v), ha="center", va="center", fontsize=8)
fig.colorbar(im, ax=ax, label="Nº de métodos que la marcan")
ax.set_title("Dónde se concentran los atípicos (blanco sin número = faltan datos)")
fig.tight_layout()
fig.savefig(DIR_GRAFICOS / "atipicos_mapa_pais_anio.png")
plt.close(fig)

print(f"\nGráficos guardados en {DIR_GRAFICOS}/ y tablas en {DIR_RESULTADOS}/")
