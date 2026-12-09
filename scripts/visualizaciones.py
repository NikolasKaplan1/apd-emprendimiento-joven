import csv
import math
import sys
import urllib.parse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from rdflib import Graph

# Rutas desde la raíz del repositorio, para poder lanzarlo desde cualquier carpeta
R = Path(__file__).resolve().parent.parent
TTL = R / "tripletas" / "emprendimiento.ttl"
EMPRENDIMIENTO = R / "datos" / "unificado" / "emprendimiento.csv"
GRAFICOS = R / "graficos"

PREFIJOS = """
PREFIX schema: <https://schema.org/>
PREFIX owl:    <http://www.w3.org/2002/07/owl#>
"""

# Nombres en español de los 10 países y de la UE-27
NOMBRES = {
    "DE": "Alemania", "ES": "España", "GR": "Grecia", "HR": "Croacia", "LU": "Luxemburgo",
    "NL": "Países Bajos", "PL": "Polonia", "SE": "Suecia", "SI": "Eslovenia", "SK": "Eslovaquia",
    "EU27": "UE-27",
}
SEXOS = {"https://schema.org/Male": "hombre", "https://schema.org/Female": "mujer"}
PLURALES = {"hombre": "hombres", "mujer": "mujeres", "total": "total"}
# Columnas del CSV que dicen si cada medida es fiable (la tasa sale de dos valores de Eurostat)
FIABILIDAD = {
    "tasa_autoempleo": ["autonomos_miles_fiable", "ocupados_miles_fiable"],
    "tea_calculada": [],
    "pobreza_asalariados": ["pobreza_asalariados_fiable"],
    "pobreza_autonomos": ["pobreza_autonomos_fiable"],
}

# Colores de Okabe-Ito, que se distinguen con daltonismo: naranja autónomos, azul asalariados,
# verde hombres y rosa mujeres
NARANJA = "#E69F00"
AZUL = "#0072B2"
VERDE = "#009E73"
ROSA = "#CC79A7"
GRIS = "#BBBBBB"
# Tramos del mapa: nombre de la capa, límites de la tasa y color (de claro a oscuro)
TRAMOS = [
    ("1 · Menos del 5 %", 0, 5, "F4A300"),
    ("2 · Del 5 al 10 %", 5, 10, "D55E00"),
    ("3 · Más del 10 %", 10, 100, "6B1D00"),
]
POCO_FIABLE = ("4 · Poco fiable según Eurostat", "999999")

# Enlace corto de w.wiki a la consulta del mapa, creado con el acortador de Wikimedia
ENLACE_CORTO = "https://w.wiki/3HBch"

# Año del mapa (V1) y años de la gráfica (V2); la TEA por persona solo llega a 2022
ANIO_MAPA = 2025
ANIOS = list(range(2015, 2026))
ANIOS_TEA = list(range(2015, 2023))

# Cuántas comprobaciones han fallado; si hay alguna, el programa acaba con error
fallos = 0


# Escribe el resultado de una comprobación (K1 a K9 de la guía) y cuenta los fallos
def comprobar(nombre, correcto, detalle):
    global fallos
    if correcto:
        print(f"✅ {nombre} · {detalle}")
    else:
        print(f"❌ {nombre} · {detalle}")
        fallos += 1


# Número con coma decimal, como en la memoria
def coma(numero, decimales=1):
    return f"{numero:.{decimales}f}".replace(".", ",")


# Saca el código del país del final de la URI; la UE-27 está como wd:Q458
def codigo_del_lugar(uri):
    final = uri.rsplit("/", 1)[1]
    return "EU27" if final == "Q458" else final


# Lee las observaciones del .ttl con SPARQL. Devuelve un diccionario
# (país, año, sexo, medida) -> (valor, poco fiable) y el identificador de Wikidata de cada país
def leer_tripletas():
    g = Graph()
    g.parse(TTL)
    filas = g.query(PREFIJOS + """
        SELECT ?lugar ?anio ?sexo ?variable ?valor ?marca WHERE {
          ?obs a schema:Observation ;
               schema:observationAbout ?lugar ;
               schema:observationDate ?anio ;
               schema:variableMeasured ?variable ;
               schema:value ?valor .
          OPTIONAL { ?obs schema:measurementQualifier ?sexo }
          OPTIONAL { ?obs schema:additionalProperty ?marca }
        }""")
    datos = {}
    for lugar, anio, sexo, variable, valor, marca in filas:
        clave = (codigo_del_lugar(str(lugar)), int(str(anio)), SEXOS.get(str(sexo), "total"),
                 str(variable).rsplit("/", 1)[1])
        datos[clave] = (float(valor), marca is not None)
    wikidata = {}
    for lugar, wd in g.query(PREFIJOS + """
        SELECT ?lugar ?wd WHERE { ?lugar a schema:Country ; owl:sameAs ?wd }"""):
        wikidata[codigo_del_lugar(str(lugar))] = str(wd).rsplit("/", 1)[1]
    return datos, wikidata


# Filas del CSV unificado, solo de los jóvenes
def leer_csv():
    with open(EMPRENDIMIENTO, encoding="utf-8") as f:
        return [fila for fila in csv.DictReader(f) if fila["grupo_edad"] == "joven"]


# K2: cada valor del .ttl tiene que ser igual al del CSV, con la misma marca de poco fiable
def comparar_con_csv(datos, filas):
    iguales = 0
    distintos = []
    claves_csv = set()
    for fila in filas:
        for variable, columnas in FIABILIDAD.items():
            if fila[variable] == "":
                continue
            clave = (fila["pais"], int(fila["anio"]), fila["sexo"], variable)
            claves_csv.add(clave)
            poco_fiable = any(fila[c] == "no" for c in columnas)
            if clave in datos and math.isclose(datos[clave][0], float(fila[variable])) \
                    and datos[clave][1] == poco_fiable:
                iguales += 1
            else:
                distintos.append(clave)
    # Lo que está en el .ttl pero no en el CSV también cuenta como fallo
    sobran = set(datos) - claves_csv
    comprobar("K2", not distintos and not sobran,
              f"{iguales} valores del .ttl iguales al CSV, con su marca de poco fiable"
              f" ({len(distintos)} distintos y {len(sobran)} que no están en el CSV)")
    if distintos or sobran:
        print("   Primeros distintos:", sorted(distintos)[:5], sorted(sobran)[:5])


# Margen de error al 95 % de una TEA: ±1,96·√(p(1−p)/n), en puntos
def margen(tea, encuestados):
    p = tea / 100
    return 1.96 * math.sqrt(p * (1 - p) / encuestados) * 100


# encuestados no está en las tripletas, así que se lee del CSV
def leer_encuestados(filas):
    return {(f["pais"], int(f["anio"]), f["sexo"]): float(f["encuestados"])
            for f in filas if f["encuestados"] != ""}


# Valor y marca de una observación; si no hay dato, (None, False)
def valor(datos, pais, anio, sexo, variable):
    return datos.get((pais, anio, sexo, variable), (None, False))


# Capa del mapa de un país: los poco fiables van aparte, en gris
def tramo_de(tasa, poco_fiable):
    if poco_fiable:
        return POCO_FIABLE
    for nombre, desde, hasta, rgb in TRAMOS:
        if desde <= tasa < hasta:
            return nombre, rgb


# Escribe la consulta de Wikidata con nuestros datos en VALUES. Wikidata pone las coordenadas (P625)
# y la bandera (P41), y pinta cada país con el color de su capa (?layer y ?rgb)
def consulta_del_mapa(datos, wikidata):
    paises = sorted((p for p in NOMBRES if p != "EU27"),
                    key=lambda p: valor(datos, p, ANIO_MAPA, "total", "tasa_autoempleo")[0])
    lineas = []
    for p in paises:
        tasa, poco_fiable = valor(datos, p, ANIO_MAPA, "total", "tasa_autoempleo")
        capa, rgb = tramo_de(tasa, poco_fiable)
        lineas.append(f'    (wd:{wikidata[p]} "{NOMBRES[p]}" "{coma(tasa, 2)} %" {tasa} "{capa}" "{rgb}")')
    consulta = "\n".join([
        "#defaultView:Map",
        "SELECT ?pais ?nombre ?autoempleo ?coordenadas ?bandera ?layer ?rgb WHERE {",
        "  VALUES (?pais ?nombre ?autoempleo ?tasa ?layer ?rgb) {",
        *lineas,
        "  }",
        "  ?pais wdt:P625 ?coordenadas .",
        "  OPTIONAL { ?pais wdt:P41 ?bandera . }",
        "}",
        "ORDER BY ?tasa",
        "",
    ])
    return paises, consulta


# Guarda la consulta (.rq) y su enlace (.url), hace K3 y, si está la captura, compone v1_mapa.png
def guardar_mapa(datos, wikidata):
    paises, consulta = consulta_del_mapa(datos, wikidata)
    (GRAFICOS / "v1_mapa_wikidata.rq").write_text(consulta, encoding="utf-8")
    url = "https://query.wikidata.org/#" + urllib.parse.quote(consulta, safe="")
    (GRAFICOS / "v1_mapa_wikidata.url").write_text(ENLACE_CORTO + "\n" + url + "\n", encoding="utf-8")
    con_valor = [p for p in paises if p in wikidata and valor(datos, p, ANIO_MAPA, "total", "tasa_autoempleo")[0] is not None]
    comprobar("K3", len(con_valor) == 10 and consulta.count("wd:Q") == 10,
              f"el mapa lleva {len(con_valor)} países, cada uno con su identificador de Wikidata y su tasa de {ANIO_MAPA}")
    captura = GRAFICOS / "v1_mapa_wikidata_captura.png"
    if captura.exists():
        dibujar_mapa(datos, paises, captura)
    else:
        print(f"⚠️  Falta {captura.name}: abre {GRAFICOS.name}/v1_mapa_wikidata.url, ejecuta la consulta"
              " y guarda una captura del mapa con ese nombre para que salga v1_mapa.png")
    return paises


# V1: la captura del mapa de Wikidata con título, leyenda con el valor de cada país y pie
def dibujar_mapa(datos, paises, captura):
    imagen = plt.imread(captura)
    alto, ancho = imagen.shape[:2]
    fig = plt.figure(figsize=(10, 10 * alto / ancho + 3))
    fig.suptitle("P4 · ¿Cuánto autoempleo joven hay y dónde?", x=0.02, ha="left",
                 fontsize=15, fontweight="bold")
    ue = valor(datos, "EU27", ANIO_MAPA, "total", "tasa_autoempleo")[0]
    fig.text(0.02, 0.945, f"Porcentaje de los ocupados de 20 a 29 años que trabajan por su cuenta, {ANIO_MAPA}.",
             fontsize=10.5)
    ax = fig.add_axes([0.02, 0.2, 0.96, 0.73])
    ax.imshow(imagen)
    ax.axis("off")
    for nombre, desde, hasta, rgb in TRAMOS + [(POCO_FIABLE[0], 0, 0, POCO_FIABLE[1])]:
        miembros = [p for p in paises if tramo_de(*valor(datos, p, ANIO_MAPA, "total", "tasa_autoempleo")) == (nombre, rgb)]
        if miembros:
            texto = ", ".join(f"{NOMBRES[p]} {coma(valor(datos, p, ANIO_MAPA, 'total', 'tasa_autoempleo')[0])}" for p in miembros)
            ax.scatter([], [], s=90, color="#" + rgb, edgecolor="black", label=f"{nombre[4:]}: {texto}")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.01), fontsize=9.5, frameon=False,
              title="Capas del mapa (tasa en %)", title_fontsize=10, alignment="left")
    fig.text(0.02, 0.065, f"Referencia: la UE-27 tiene un {coma(ue, 2)} %. No es un país, así que no tiene punto en el mapa.\n"
             "Fuente: Eurostat (yth_empl_040 y lfsa_egaps), a partir de tripletas/emprendimiento.ttl."
             f" Mapa y coordenadas: Wikidata Query Service ({ENLACE_CORTO}).", fontsize=8.5, color="#444444",
             linespacing=1.6)
    fig.savefig(GRAFICOS / "v1_mapa.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


# Valores y marcas de una medida a lo largo de los años
def serie(datos, pais, sexo, variable, anios):
    valores = [valor(datos, pais, a, sexo, variable) for a in anios]
    return [v for v, _ in valores], [m for _, m in valores]


# Dibuja una línea; los años sin dato quedan como hueco (NaN) y los poco fiables, en hueco blanco
def dibujar_linea(ax, anios, valores, marcas, color, estilo, marcador, etiqueta):
    y = [math.nan if v is None else v for v in valores]
    ax.plot(anios, y, color=color, linestyle=estilo, linewidth=2.2, label=etiqueta, zorder=3)
    for a, v, poco_fiable in zip(anios, valores, marcas):
        if v is not None:
            ax.plot(a, v, marker=marcador, markersize=7, color=color, zorder=4,
                    markerfacecolor="white" if poco_fiable else color, markeredgewidth=1.8)


# Puesto de España en TEA ese año, de mayor a menor, entre los países con dato
def puesto_de_espana(datos, anio):
    teas = {p: valor(datos, p, anio, "total", "tea_calculada")[0] for p in NOMBRES if p != "EU27"}
    teas = {p: t for p, t in teas.items() if t is not None}
    orden = sorted(teas, key=teas.get, reverse=True)
    return orden.index("ES") + 1, len(orden)


# Panel de arriba (P3): riesgo de pobreza de autónomos y asalariados, España y UE-27
def panel_pobreza(ax, datos):
    es_aut, m_es_aut = serie(datos, "ES", "total", "pobreza_autonomos", ANIOS)
    es_asa, m_es_asa = serie(datos, "ES", "total", "pobreza_asalariados", ANIOS)
    ue_aut, m_ue_aut = serie(datos, "EU27", "total", "pobreza_autonomos", ANIOS)
    ue_asa, m_ue_asa = serie(datos, "EU27", "total", "pobreza_asalariados", ANIOS)
    ax.fill_between(ANIOS, es_asa, es_aut, color=NARANJA, alpha=0.12, label="Brecha en España", zorder=1)
    dibujar_linea(ax, ANIOS, es_aut, m_es_aut, NARANJA, "-", "o", "España, autónomos")
    dibujar_linea(ax, ANIOS, es_asa, m_es_asa, AZUL, "-", "s", "España, asalariados")
    dibujar_linea(ax, ANIOS, ue_aut, m_ue_aut, NARANJA, "--", "o", "UE-27, autónomos")
    dibujar_linea(ax, ANIOS, ue_asa, m_ue_asa, AZUL, "--", "s", "UE-27, asalariados")
    ax.plot([], [], "o", color="gray", markerfacecolor="white", markeredgewidth=1.8,
            label="Hueco: poco fiable según Eurostat")
    ax.set_title("P3 · ¿Qué diferencia de riesgo de pobreza hay entre un joven autónomo y uno asalariado?",
                 loc="left", fontsize=11.5, fontweight="bold")
    ax.set_ylabel("Ocupados en riesgo de pobreza (%)")
    ax.set_ylim(0, 45)
    ax.set_xticks(ANIOS)
    ax.legend(ncol=3, fontsize=8.5, loc="upper right", frameon=False)
    return es_aut, es_asa


# Panel de abajo a la izquierda (P1): España con su margen frente a la banda de los demás países
def panel_tea_espana(ax, datos, encuestados):
    otros = [p for p in NOMBRES if p not in ("ES", "EU27")]
    minimos, maximos = [], []
    for a in ANIOS_TEA:
        teas = [valor(datos, p, a, "total", "tea_calculada")[0] for p in otros]
        teas = [t for t in teas if t is not None]
        minimos.append(min(teas))
        maximos.append(max(teas))
    ax.fill_between(ANIOS_TEA, minimos, maximos, color=GRIS, alpha=0.45, linewidth=0,
                    label="Los demás países, del menor al mayor")
    tea_es, _ = serie(datos, "ES", "total", "tea_calculada", ANIOS_TEA)
    margenes = [margen(t, encuestados[("ES", a, "total")]) for t, a in zip(tea_es, ANIOS_TEA)]
    ax.errorbar(ANIOS_TEA, tea_es, yerr=margenes, color="black", marker="o", linewidth=2.2,
                capsize=3, label="España, con su margen al 95 %", zorder=4)
    for a, t in zip(ANIOS_TEA, tea_es):
        puesto, total = puesto_de_espana(datos, a)
        ax.text(a, 0.6, f"{puesto}.º/{total}", ha="center", fontsize=8.5, color="#444444")
    ax.plot([], [], " ", label="9.º/10: puesto de España entre los países con dato")
    ax.set_title("P1 · ¿Se emprende más o menos en España\nque en otros países de la UE?", loc="left",
                 fontsize=11.5, fontweight="bold")
    ax.set_ylabel("TEA de los jóvenes (%)")
    ax.set_ylim(0, 25)
    ax.set_xlim(2014.5, 2022.5)
    ax.set_xticks(ANIOS_TEA)
    ax.legend(fontsize=8.5, loc="upper left", frameon=False)
    return tea_es


# Panel de abajo a la derecha (P5): hombres y mujeres en España, cada uno con su margen
def panel_sexo(ax, datos, encuestados):
    resultado = {}
    for sexo, color, marcador, desplazamiento, etiqueta in [
            ("hombre", VERDE, "^", -0.1, "Hombres"), ("mujer", ROSA, "v", 0.1, "Mujeres")]:
        tea, _ = serie(datos, "ES", sexo, "tea_calculada", ANIOS_TEA)
        margenes = [margen(t, encuestados[("ES", a, sexo)]) for t, a in zip(tea, ANIOS_TEA)]
        ax.errorbar([a + desplazamiento for a in ANIOS_TEA], tea, yerr=margenes, color=color,
                    marker=marcador, markersize=7, linewidth=2.2, capsize=3, label=f"{etiqueta}, con su margen al 95 %")
        resultado[sexo] = list(zip(tea, margenes))
    # Solo marcamos ≠ cuando los dos márgenes no se tocan
    for a, (h, mh), (m, mm) in zip(ANIOS_TEA, resultado["hombre"], resultado["mujer"]):
        if h + mh < m - mm or m + mm < h - mh:
            ax.text(a, max(h + mh, m + mm) + 0.5, "≠", ha="center", fontsize=13, fontweight="bold")
    ax.set_title("P5 · ¿Emprenden más los hombres o las mujeres?\nEspaña", loc="left", fontsize=11.5,
                 fontweight="bold")
    ax.set_ylim(0, 14)
    ax.set_xlim(2014.5, 2022.5)
    ax.set_xticks(ANIOS_TEA)
    ax.plot([], [], " ", label="≠ los márgenes no se tocan: diferencia clara")
    ax.legend(fontsize=8.5, loc="upper left", frameon=False)
    return resultado


# V2: los tres paneles con el mismo eje de años; guarda v2_evolucion.png y hace K8
def dibujar_evolucion(datos, encuestados):
    fig = plt.figure(figsize=(12, 10.5))
    rejilla = GridSpec(2, 2, figure=fig, height_ratios=[1, 1], hspace=0.38, wspace=0.18, top=0.92)
    ax_pobreza = fig.add_subplot(rejilla[0, :])
    ax_tea = fig.add_subplot(rejilla[1, 0])
    ax_sexo = fig.add_subplot(rejilla[1, 1])
    fig.suptitle("Jóvenes de 20 a 29 años: España frente a Europa", x=0.06, ha="left", fontsize=15,
                 fontweight="bold")
    pobreza = panel_pobreza(ax_pobreza, datos)
    tea_es = panel_tea_espana(ax_tea, datos, encuestados)
    sexo = panel_sexo(ax_sexo, datos, encuestados)
    for ax in (ax_pobreza, ax_tea, ax_sexo):
        ax.grid(axis="y", color="#E5E5E5")
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlabel("Año")
    fig.text(0.06, 0.015,
             "Riesgo de pobreza: ocupados con una renta del hogar por debajo del 60 % de la mediana de su país."
             " TEA: jóvenes que están montando un negocio o tienen uno de menos de 3,5 años.\n"
             "El margen es ±1,96·√(p(1−p)/n), con n los encuestados; con los pesos del GEM es algo mayor."
             " La TEA por persona acaba en 2022, Luxemburgo no la tiene desde 2018 y la UE-27 no tiene TEA.\n"
             f"En 2025 la pobreza de los autónomos jóvenes de España baja del {coma(pobreza[0][-2])} % al {coma(pobreza[0][-1])} %:"
             " no es un atípico (DECISIONES.md, 13/11) y Eurostat no lo marca como poco fiable.\n"
             "Fuentes: Eurostat ilc_iw01 (arriba) y GEM, encuesta de población adulta, TEA calculada por nosotros"
             " (abajo), leídas de tripletas/emprendimiento.ttl.", fontsize=8, color="#444444")
    fig.savefig(GRAFICOS / "v2_evolucion.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    ejes = [ax_pobreza.get_ylim()[0], ax_tea.get_ylim()[0], ax_sexo.get_ylim()[0]]
    comprobar("K8", all(e == 0 for e in ejes), "los tres ejes empiezan en 0 y cada panel tiene una sola escala")
    return pobreza, tea_es, sexo


# K4: tres valores mirados a mano y K6: los dos márgenes de la tabla 3 de la guía
def comprobar_valores(datos, encuestados):
    esperados = [
        (("ES", 2025, "total", "tasa_autoempleo"), 5.63),
        (("ES", 2024, "total", "pobreza_autonomos"), 22.7),
        (("ES", 2024, "total", "pobreza_asalariados"), 8.3),
    ]
    for clave, esperado in esperados:
        comprobar("K4", math.isclose(datos[clave][0], esperado),
                  f"{clave[0]} {clave[1]} {clave[3]} = {coma(datos[clave][0], 2)} (esperado {coma(esperado, 2)})")
    for pais, anio, sexo, esperado in [("SI", 2020, "mujer", 3.0), ("ES", 2022, "hombre", 0.8)]:
        m = margen(datos[(pais, anio, sexo, "tea_calculada")][0], encuestados[(pais, anio, sexo)])
        comprobar("K6", round(m, 1) == esperado, f"margen de {NOMBRES[pais]} {anio}, {PLURALES[sexo]}: ±{coma(m, 2)} (esperado ±{coma(esperado)})")


# K5: los poco fiables se dibujan distintos en las dos visualizaciones
def comprobar_poco_fiables(datos, paises):
    marcados = []
    for pais in ("ES", "EU27"):
        for variable in ("pobreza_autonomos", "pobreza_asalariados"):
            _, marcas = serie(datos, pais, "total", variable, ANIOS)
            marcados += [f"{NOMBRES[pais]} {a}" for a, m in zip(ANIOS, marcas) if m]
    comprobar("K5", len(marcados) > 0, f"V2 dibuja en hueco los {len(marcados)} valores poco fiables de P3: {', '.join(marcados)}")
    en_gris = [NOMBRES[p] for p in paises
               if tramo_de(*valor(datos, p, ANIO_MAPA, "total", "tasa_autoempleo")) == POCO_FIABLE]
    marcados_mapa = [NOMBRES[p] for p in paises if valor(datos, p, ANIO_MAPA, "total", "tasa_autoempleo")[1]]
    comprobar("K5", en_gris == marcados_mapa, f"V1 pone en su propia capa gris los poco fiables: {', '.join(en_gris)}")


# K9: la respuesta de cada pregunta en una frase, con los datos, para la memoria
def respuestas(datos, paises, pobreza, tea_es, sexo):
    tasas = [valor(datos, p, ANIO_MAPA, "total", "tasa_autoempleo")[0] for p in paises]
    es = valor(datos, "ES", ANIO_MAPA, "total", "tasa_autoempleo")[0]
    ue = valor(datos, "EU27", ANIO_MAPA, "total", "tasa_autoempleo")[0]
    puesto_tasa = sorted(tasas, reverse=True).index(es) + 1
    print(f"\nK9 · P4 (V1): en {ANIO_MAPA} el autoempleo joven va del {coma(tasas[0])} % de {NOMBRES[paises[0]]}"
          f" al {coma(tasas[-1])} % de {NOMBRES[paises[-1]]}. España, con un {coma(es)} %, está por debajo"
          f" de la UE-27 ({coma(ue)} %) y es la {puesto_tasa}.ª de 10.")
    es_aut, es_asa = pobreza
    brechas = [a - b for a, b in zip(es_aut, es_asa)]
    print(f"K9 · P3 (V2): en España un joven autónomo tiene más riesgo de pobreza que uno asalariado todos los años"
          f" de {ANIOS[0]} a {ANIOS[-1]}, entre {coma(min(brechas))} y {coma(max(brechas))} puntos más"
          f" ({coma(brechas[-2])} en {ANIOS[-2]} y {coma(brechas[-1])} en {ANIOS[-1]}).")
    puestos = [puesto_de_espana(datos, a) for a in ANIOS_TEA]
    print(f"K9 · P1 (V2): España emprende menos que la mayoría: de {ANIOS_TEA[0]} a {ANIOS_TEA[-1]} queda entre el"
          f" {min(p for p, _ in puestos)}.º y el {max(p for p, _ in puestos)}.º puesto de los {min(n for _, n in puestos)}"
          f" o {max(n for _, n in puestos)} países con dato, con una TEA joven de {coma(min(tea_es))} a {coma(max(tea_es))} %.")
    claros = [a for a, (h, mh), (m, mm) in zip(ANIOS_TEA, sexo["hombre"], sexo["mujer"])
              if h + mh < m - mm or m + mm < h - mh]
    mas_mujeres = [a for a in claros if dict(zip(ANIOS_TEA, sexo["mujer"]))[a][0] > dict(zip(ANIOS_TEA, sexo["hombre"]))[a][0]]
    mas_hombres = [a for a in claros if a not in mas_mujeres]
    print(f"K9 · P5 (V2): en España la diferencia entre hombres y mujeres solo es clara en {len(claros)} de"
          f" {len(ANIOS_TEA)} años: más los hombres en {', '.join(map(str, mas_hombres)) or 'ninguno'}"
          f" y más las mujeres en {', '.join(map(str, mas_mujeres)) or 'ninguno'}. El resto de años los márgenes se solapan.")


# Lee los datos, comprueba, dibuja y acaba con «Todo cuadra» o con código de error
def main():
    GRAFICOS.mkdir(exist_ok=True)
    datos, wikidata = leer_tripletas()
    filas = leer_csv()
    encuestados = leer_encuestados(filas)
    print(f"Leídas {len(datos)} observaciones de {TTL.relative_to(R)}\n")
    comparar_con_csv(datos, filas)
    paises = guardar_mapa(datos, wikidata)
    pobreza, tea_es, sexo = dibujar_evolucion(datos, encuestados)
    comprobar_valores(datos, encuestados)
    comprobar_poco_fiables(datos, paises)
    respuestas(datos, paises, pobreza, tea_es, sexo)
    if fallos:
        print(f"\n{fallos} comprobaciones fallan")
        sys.exit(1)
    print("\nTodo cuadra")


if __name__ == "__main__":
    main()
