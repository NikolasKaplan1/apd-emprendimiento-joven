"""Pasa a tripletas con schema.org el perfil joven (20-29) (Apartado 5).

Lee datos/limpios/territorio.csv y datos/unificado/emprendimiento.csv y genera
tripletas/emprendimiento.ttl con el modelo de la guía del A5 (apartado 4):

  Country (10)              cada país, enlazado con Wikidata por owl:sameAs
  StatisticalVariable (4)   qué se mide, con su método y su fuente
  Observation (1.215)       cada valor: país, año, sexo, variable, valor y unidad
  PropertyValue (1)         la marca «fiable: false», compartida por los poco fiables
  Dataset (1)               el envoltorio del conjunto: título, licencia, autores y fuentes
  Person (4)                los autores (creator), de la Universidad de Alicante
  Organization (3)          Eurostat y el GEM (sourceOrganization) y la UA (publisher)

El Dataset se une a las observaciones a través de sus variables
(variableMeasured) y sus países (spatialCoverage). No se pone isPartOf en cada
observación, porque schema.org solo lo admite en obras (CreativeWork) (D86).

Se mapean columnas, no valores: el modelo se define una vez y el bucle lo
aplica fila a fila. Se comprueba con scripts/comprobar_tripletas.py.

Uso, desde la raíz del repositorio (necesita rdflib, pip install rdflib):
  python3 scripts/generar_tripletas.py
"""
import csv
from decimal import Decimal
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, XSD

R = Path(__file__).resolve().parent.parent
TERRITORIO = R / "datos" / "limpios" / "territorio.csv"
EMPRENDIMIENTO = R / "datos" / "unificado" / "emprendimiento.csv"
SALIDA = R / "tripletas" / "emprendimiento.ttl"

# Espacios de nombres. La base es nuestra (D77): las URIs identifican, no abren
# ninguna página. Wikidata y schema.org ya existen.
SCHEMA = Namespace("https://schema.org/")
WD = Namespace("http://www.wikidata.org/entity/")
BASE = "https://github.com/NikolasKaplan1/apd-emprendimiento-joven/id/"
PAIS = Namespace(BASE + "pais/")
VAR = Namespace(BASE + "variable/")
OBS = Namespace(BASE + "observacion/")
MARCA = Namespace(BASE + "marca/")
CONJUNTO = Namespace(BASE + "conjunto/")
PERSONA = Namespace(BASE + "persona/")
ORG = Namespace(BASE + "organizacion/")

# Las 4 medidas que pasan (D76), con su descripción en dos idiomas y su método
# de medida (fuente y fórmula), que va a measurementMethod.
# Sale de docs/diccionario_medidas.md. Todas son porcentajes.
VARIABLES = {
    "tasa_autoempleo": {
        "es": ("Tasa de autoempleo, 20-29 años",
               "Porcentaje de ocupados de 20 a 29 años que trabajan por cuenta propia"),
        "en": ("Self-employment rate, aged 20-29",
               "Percentage of employed people aged 20-29 who are self-employed"),
        "metodo": ("Eurostat yth_empl_040 (autónomos) y lfsa_egaps (ocupados). "
                   "Autónomos ÷ ocupados × 100, redondeada a 2 decimales",
                   "Eurostat yth_empl_040 (self-employed) and lfsa_egaps (employed). "
                   "Self-employed ÷ employed × 100, rounded to 2 decimals"),
    },
    "tea_calculada": {
        "es": ("Actividad emprendedora temprana (TEA), 20-29 años",
               "Porcentaje de personas de 20 a 29 años que están creando una empresa "
               "o tienen una de menos de 42 meses"),
        "en": ("Total early-stage Entrepreneurial Activity (TEA), aged 20-29",
               "Percentage of people aged 20-29 who are starting a business "
               "or own one younger than 42 months"),
        "metodo": ("GEM, encuesta de población adulta (APS) por persona. "
                   "Media ponderada: Σ(peso × TEA) ÷ Σ(peso) × 100",
                   "GEM Adult Population Survey (APS), per respondent. "
                   "Weighted mean: Σ(weight × TEA) ÷ Σ(weight) × 100"),
    },
    "pobreza_asalariados": {
        "es": ("Riesgo de pobreza de los asalariados, 20-29 años",
               "Porcentaje de asalariados de 20 a 29 años cuya renta equivalente del hogar "
               "está por debajo del 60 % de la mediana de su país"),
        "en": ("In-work at-risk-of-poverty rate of employees, aged 20-29",
               "Percentage of employees aged 20-29 whose equivalised household income "
               "is below 60 % of the national median"),
        "metodo": ("Eurostat ilc_iw01", "Eurostat ilc_iw01"),
    },
    "pobreza_autonomos": {
        "es": ("Riesgo de pobreza de los autónomos, 20-29 años",
               "Porcentaje de autónomos de 20 a 29 años cuya renta equivalente del hogar "
               "está por debajo del 60 % de la mediana de su país"),
        "en": ("In-work at-risk-of-poverty rate of the self-employed, aged 20-29",
               "Percentage of self-employed people aged 20-29 whose equivalised household "
               "income is below 60 % of the national median"),
        "metodo": ("Eurostat ilc_iw01", "Eurostat ilc_iw01"),
    },
}

# Qué columnas _fiable decide si una medida es poco fiable. La tasa de autoempleo
# no tiene columna propia: hereda la de las dos cifras de las que sale
# (diccionario de medidas y pregunta P-A). El GEM no tiene banderas.
FIABILIDAD = {
    "tasa_autoempleo": ["autonomos_miles_fiable", "ocupados_miles_fiable"],
    "tea_calculada": [],
    "pobreza_asalariados": ["pobreza_asalariados_fiable"],
    "pobreza_autonomos": ["pobreza_autonomos_fiable"],
}

# El conjunto de datos (D86): autores, organizaciones y lo que cubre
AUTORES = {
    "german_hurtado": "Germán Hurtado Rodríguez",
    "nikolas_kaplan": "Nikolas Moses Kaplan",
    "rares_mocanu": "Rares Andrei Mocanu",
    "alejandro_parraga": "Alejandro Párraga Sánchez",
}
ORGANIZACIONES = {
    "eurostat": ("Eurostat", "https://ec.europa.eu/eurostat"),
    "gem": ("Global Entrepreneurship Monitor (GEM)", "https://www.gemconsortium.org"),
    "ua": ("Universidad de Alicante", "https://www.ua.es"),
}
DATASET = {
    "es": ("Emprender siendo joven en España frente a Europa",
           "Autoempleo, actividad emprendedora temprana (TEA) y riesgo de pobreza de los "
           "jóvenes de 20 a 29 años en España, otros 9 países de la UE y la UE-27, de 2015 a 2025"),
    "en": ("Youth entrepreneurship in Spain compared with Europe",
           "Self-employment, early-stage entrepreneurial activity (TEA) and in-work poverty "
           "of young people aged 20-29 in Spain, 9 other EU countries and the EU-27, 2015-2025"),
}

# Vocabulario controlado para el sexo: el total no lleva marca
SEXO = {"hombre": SCHEMA.Male, "mujer": SCHEMA.Female, "total": None}

g = Graph()
for prefijo, ns in [("schema", SCHEMA), ("wd", WD), ("owl", OWL), ("pais", PAIS),
                    ("var", VAR), ("obs", OBS), ("marca", MARCA), ("conjunto", CONJUNTO),
                    ("persona", PERSONA), ("organizacion", ORG)]:
    g.bind(prefijo, ns)

# --- 1. Países -------------------------------------------------------------
# Una fila de territorio.csv → un Country. El agregado EU27 no es un país: no
# se crea, y sus observaciones apuntarán a la UE en Wikidata (wd:Q458).
destino = {}  # código de país del CSV → URI a la que apunta observationAbout
with open(TERRITORIO, encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        if fila["es_agregado"] == "si":
            destino[fila["pais"]] = WD[fila["id_wikidata"]]
            continue
        pais = PAIS[fila["pais"]]
        destino[fila["pais"]] = pais
        g.add((pais, RDF.type, SCHEMA.Country))
        g.add((pais, SCHEMA.name, Literal(fila["nombre_es"], lang="es")))
        g.add((pais, SCHEMA.name, Literal(fila["nombre_en"], lang="en")))
        # ISO y Eurostat: solo difieren en Grecia (GR / EL). Si son iguales, rdflib
        # guarda una sola tripleta, porque un grafo no repite tripletas.
        g.add((pais, SCHEMA.identifier, Literal(fila["pais"])))
        g.add((pais, SCHEMA.identifier, Literal(fila["codigo_eurostat"])))
        # El enriquecimiento: nuestra España es la España de Wikidata
        g.add((pais, OWL.sameAs, WD[fila["id_wikidata"]]))

# --- 2. Variables ----------------------------------------------------------
for medida, d in VARIABLES.items():
    var = VAR[medida]
    g.add((var, RDF.type, SCHEMA.StatisticalVariable))
    for idioma in ("es", "en"):
        nombre, descripcion = d[idioma]
        g.add((var, SCHEMA.name, Literal(nombre, lang=idioma)))
        g.add((var, SCHEMA.description, Literal(descripcion, lang=idioma)))
    for idioma, metodo in zip(("es", "en"), d["metodo"]):
        g.add((var, SCHEMA.measurementMethod, Literal(metodo, lang=idioma)))

# --- 3. Marca de poco fiable ----------------------------------------------
# Un solo PropertyValue que comparten todas las observaciones marcadas, en vez
# de repetir name/value en cada una
POCO_FIABLE = MARCA["poco_fiable"]
g.add((POCO_FIABLE, RDF.type, SCHEMA.PropertyValue))
g.add((POCO_FIABLE, SCHEMA.name, Literal("fiable")))
g.add((POCO_FIABLE, SCHEMA.value, Literal(False)))

# --- 4. Observaciones -------------------------------------------------------
# Una por cada celda con dato: fila joven × medida. La edad no es una propiedad,
# va en el nombre de la variable («20-29 años»).
with open(EMPRENDIMIENTO, encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        if fila["grupo_edad"] != "joven":
            continue
        for medida in VARIABLES:
            if fila[medida] == "":
                continue  # sin dato no hay observación
            obs = OBS[f"{fila['pais']}-{fila['anio']}-{fila['sexo']}-joven-{medida}"]
            g.add((obs, RDF.type, SCHEMA.Observation))
            g.add((obs, SCHEMA.variableMeasured, VAR[medida]))
            g.add((obs, SCHEMA.observationAbout, destino[fila["pais"]]))
            # observationDate pide fecha, pero el dato es anual: gYear es la fecha
            # con precisión de año (pregunta P-B)
            g.add((obs, SCHEMA.observationDate, Literal(fila["anio"], datatype=XSD.gYear)))
            if SEXO[fila["sexo"]] is not None:
                g.add((obs, SCHEMA.measurementQualifier, SEXO[fila["sexo"]]))
            # Decimal y no float, para que 4.77 se escriba 4.77 y no 4.7699999…
            g.add((obs, SCHEMA.value, Literal(Decimal(fila[medida]))))
            g.add((obs, SCHEMA.unitText, Literal("%")))
            if any(fila[c] == "no" for c in FIABILIDAD[medida]):
                g.add((obs, SCHEMA.additionalProperty, POCO_FIABLE))

# --- 5. Conjunto de datos (D86) ---------------------------------------------
# La «portada»: qué es, quién lo hizo, de dónde salen los datos y qué cubre
for clave, (nombre, url) in ORGANIZACIONES.items():
    org = ORG[clave]
    g.add((org, RDF.type, SCHEMA.Organization))
    g.add((org, SCHEMA.name, Literal(nombre)))
    g.add((org, SCHEMA.url, URIRef(url)))

conjunto = CONJUNTO["emprendimiento_joven"]
g.add((conjunto, RDF.type, SCHEMA.Dataset))
for idioma, (nombre, descripcion) in DATASET.items():
    g.add((conjunto, SCHEMA.name, Literal(nombre, lang=idioma)))
    g.add((conjunto, SCHEMA.description, Literal(descripcion, lang=idioma)))
g.add((conjunto, SCHEMA.url, URIRef(BASE.removesuffix("id/"))))
g.add((conjunto, SCHEMA.license, URIRef("https://creativecommons.org/licenses/by/4.0/")))
g.add((conjunto, SCHEMA.temporalCoverage, Literal("2015/2025")))
g.add((conjunto, SCHEMA.publisher, ORG["ua"]))
for clave in ("eurostat", "gem"):
    g.add((conjunto, SCHEMA.sourceOrganization, ORG[clave]))
for clave, nombre in AUTORES.items():
    persona = PERSONA[clave]
    g.add((persona, RDF.type, SCHEMA.Person))
    g.add((persona, SCHEMA.name, Literal(nombre)))
    g.add((persona, SCHEMA.affiliation, ORG["ua"]))
    g.add((conjunto, SCHEMA.creator, persona))
for medida in VARIABLES:
    g.add((conjunto, SCHEMA.variableMeasured, VAR[medida]))
for lugar in set(destino.values()):  # los 10 países y la UE (wd:Q458)
    g.add((conjunto, SCHEMA.spatialCoverage, lugar))

SALIDA.parent.mkdir(exist_ok=True)
g.serialize(SALIDA, format="turtle")
print(f"{len(g)} tripletas escritas en {SALIDA.relative_to(R)}")
