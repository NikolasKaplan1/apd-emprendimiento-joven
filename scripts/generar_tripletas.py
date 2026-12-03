"""Pasa a tripletas con schema.org una parte de los datos (A5).

Lee datos/limpios/territorio.csv y datos/unificado/emprendimiento.csv y genera
tripletas/emprendimiento.ttl con el modelo de la guía del A5.

Uso, desde la raíz del repositorio:
  .venv/bin/python scripts/generar_tripletas.py
"""
import csv
from pathlib import Path
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, XSD

R = Path(__file__).resolve().parent.parent
SCHEMA = Namespace("https://schema.org/")
WD = Namespace("http://www.wikidata.org/entity/")
BASE = "https://github.com/NikolasKaplan1/apd-emprendimiento-joven/id/"
PAIS = Namespace(BASE + "pais/")
VAR = Namespace(BASE + "variable/")
MARCA = Namespace(BASE + "marca/")
OBS = Namespace(BASE + "observacion/")

g = Graph()
g.bind("schema", SCHEMA)
g.bind("wd", WD)
g.bind("pais", PAIS)
g.bind("owl", OWL)
g.bind("var", VAR)
g.bind("marca", MARCA)
g.bind("obs", OBS)

with open(R / "datos" / "limpios" / "territorio.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["es_agregado"] == "si":
            continue
        pais = PAIS[r["pais"]]
        g.add((pais, RDF.type, SCHEMA.Country))
        g.add((pais, SCHEMA.name, Literal(r["nombre_es"], lang="es")))
        g.add((pais, SCHEMA.name, Literal(r["nombre_en"], lang="en")))
        g.add((pais, SCHEMA.identifier, Literal(r["pais"])))
        g.add((pais, SCHEMA.identifier, Literal(r["codigo_eurostat"])))
        g.add((pais, OWL.sameAs, WD[r["id_wikidata"]]))

variables = {
    "tasa_autoempleo": (
        "Tasa de autoempleo, 20-29 años",
        "Self-employment rate, aged 20-29",
        "Porcentaje de ocupados de 20 a 29 años que trabajan como autónomos",
        "Percentage of employed people aged 20-29 who are self-employed",
        "Eurostat yth_empl_040 y lfsa_egaps. Autónomos entre ocupados por 100",
        "Eurostat yth_empl_040 and lfsa_egaps. Self-employed divided by employed, times 100",
    ),
    "tea_calculada": (
        "TEA calculada, 20-29 años",
        "Total early-stage Entrepreneurial Activity (TEA), aged 20-29",
        "Porcentaje de personas de 20 a 29 años que están creando un negocio o tienen uno nuevo, calculado desde cada persona encuestada",
        "Percentage of people aged 20-29 who are starting a business or own a new one, calculated from each respondent",
        "GEM, encuesta a adultos (APS) por persona. Media ponderada con el peso de cada encuestado",
        "GEM Adult Population Survey (APS), per respondent. Weighted mean using the weight of each respondent",
    ),
    "pobreza_asalariados": (
        "Riesgo de pobreza de los asalariados, 20-29 años",
        "In-work at-risk-of-poverty rate of employees, aged 20-29",
        "Porcentaje de asalariados de 20 a 29 años cuya renta equivalente del hogar está por debajo del 60 % de la mediana de su país",
        "Percentage of employees aged 20-29 whose equivalised household income is below 60 % of the national median",
        "Eurostat ilc_iw01",
        "Eurostat ilc_iw01",
    ),
    "pobreza_autonomos": (
        "Riesgo de pobreza de los autónomos, 20-29 años",
        "In-work at-risk-of-poverty rate of self-employed people, aged 20-29",
        "Porcentaje de autónomos de 20 a 29 años cuya renta equivalente del hogar está por debajo del 60 % de la mediana de su país",
        "Percentage of self-employed people aged 20-29 whose equivalised household income is below 60 % of the national median",
        "Eurostat ilc_iw01",
        "Eurostat ilc_iw01",
    ),
}

for medida, (nombre_es, nombre_en, desc_es, desc_en, metodo_es, metodo_en) in variables.items():
    v = VAR[medida]
    g.add((v, RDF.type, SCHEMA.StatisticalVariable))
    g.add((v, SCHEMA.name, Literal(nombre_es, lang="es")))
    g.add((v, SCHEMA.name, Literal(nombre_en, lang="en")))
    g.add((v, SCHEMA.description, Literal(desc_es, lang="es")))
    g.add((v, SCHEMA.description, Literal(desc_en, lang="en")))
    g.add((v, SCHEMA.measurementMethod, Literal(metodo_es, lang="es")))
    g.add((v, SCHEMA.measurementMethod, Literal(metodo_en, lang="en")))

marca = MARCA["poco_fiable"]
g.add((marca, RDF.type, SCHEMA.PropertyValue))
g.add((marca, SCHEMA.name, Literal("fiable")))
g.add((marca, SCHEMA.value, Literal(False)))

medidas = ["tasa_autoempleo", "tea_calculada", "pobreza_asalariados", "pobreza_autonomos"]
sexos = {"hombre": SCHEMA.Male, "mujer": SCHEMA.Female}

with open(R / "datos" / "unificado" / "emprendimiento.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["grupo_edad"] != "joven":
            continue
        if r["pais"] == "EU27":
            sobre = WD["Q458"]
        else:
            sobre = PAIS[r["pais"]]
        for medida in medidas:
            if r[medida] == "":
                continue
            obs = OBS[r["pais"] + "-" + r["anio"] + "-" + r["sexo"] + "-joven-" + medida]
            g.add((obs, RDF.type, SCHEMA.Observation))
            g.add((obs, SCHEMA.variableMeasured, VAR[medida]))
            g.add((obs, SCHEMA.observationAbout, sobre))
            g.add((obs, SCHEMA.observationDate, Literal(r["anio"], datatype=XSD.gYear)))
            if r["sexo"] in sexos:
                g.add((obs, SCHEMA.measurementQualifier, sexos[r["sexo"]]))
            g.add((obs, SCHEMA.value, Literal(r[medida], datatype=XSD.decimal)))
            g.add((obs, SCHEMA.unitText, Literal("%")))
            if medida == "tasa_autoempleo":
                fiable = r["autonomos_miles_fiable"] != "no" and r["ocupados_miles_fiable"] != "no"
            elif medida.startswith("pobreza"):
                fiable = r[medida + "_fiable"] != "no"
            else:
                fiable = True
            if not fiable:
                g.add((obs, SCHEMA.additionalProperty, marca))

salida = R / "tripletas" / "emprendimiento.ttl"
salida.parent.mkdir(exist_ok=True)
g.serialize(salida, format="turtle")
print(len(g), "tripletas en", salida.relative_to(R))
