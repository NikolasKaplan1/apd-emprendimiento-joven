"""Pasa el perfil joven (20-29) a tripletas con schema.org (Apartado 5).

Lee los CSV del repositorio y escribe tripletas/emprendimiento.ttl siguiendo
el modelo y el mapeo de la guía del A5 (apartados 4 y 5):

  - 10 schema:Country, uno por país, enlazados con Wikidata (owl:sameAs).
  - 4 schema:StatisticalVariable, una por medida, descritas en español e inglés.
  - 1.215 schema:Observation, una por cada celda con valor del perfil joven.
  - 1 schema:PropertyValue compartido, la marca de «poco fiable».

La UE-27 no es un país: sus observaciones apuntan directamente a wd:Q458.

Uso, desde la raíz del repositorio:
  .venv/bin/python scripts/generar_tripletas.py
Después se comprueba con:
  .venv/bin/python scripts/comprobar_tripletas.py
"""
import csv
from decimal import Decimal
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, XSD

R = Path(__file__).resolve().parent.parent
TERRITORIO = R / "datos" / "limpios" / "territorio.csv"
EMPRENDIMIENTO = R / "datos" / "unificado" / "emprendimiento.csv"
SALIDA = R / "tripletas" / "emprendimiento.ttl"

# Espacios de nombres. La base es solo un identificador (D77): esas
# direcciones no abren ninguna página.
BASE = "https://github.com/NikolasKaplan1/apd-emprendimiento-joven/id/"
SCHEMA = Namespace("https://schema.org/")
WD = Namespace("http://www.wikidata.org/entity/")
PAIS = Namespace(BASE + "pais/")
VAR = Namespace(BASE + "variable/")
OBS = Namespace(BASE + "observacion/")
MARCA = Namespace(BASE + "marca/")

# El sexo va en measurementQualifier con el vocabulario de schema.org
# (gender solo vale para Person). El total no lleva marca.
SEXO = {"hombre": SCHEMA.Male, "mujer": SCHEMA.Female, "total": None}

# Las 4 medidas que pasan (D76), descritas a mano a partir de
# docs/diccionario_medidas.md. Todas son porcentajes.
VARIABLES = {
    "tasa_autoempleo": {
        "name": ("Tasa de autoempleo de 20 a 29 años",
                 "Self-employment rate, aged 20-29"),
        "description": (
            "Porcentaje de personas ocupadas de 20 a 29 años que trabajan por cuenta propia "
            "(autónomos ÷ ocupados × 100).",
            "Percentage of employed people aged 20-29 who are self-employed "
            "(self-employed ÷ employed × 100)."),
        "measurementMethod": (
            "Calculada por el grupo a partir de Eurostat: autónomos de yth_empl_040 entre "
            "ocupados de lfsa_egaps, redondeada a 2 decimales. Si alguno de los dos datos es "
            "poco fiable, la tasa también lo es.",
            "Computed by the team from Eurostat: self-employed from yth_empl_040 divided by "
            "employed from lfsa_egaps, rounded to 2 decimals. If either figure is flagged as "
            "low reliability, so is the rate."),
    },
    "tea_calculada": {
        "name": ("Actividad emprendedora en fase inicial (TEA) de 20 a 29 años",
                 "Total early-stage entrepreneurial activity (TEA), aged 20-29"),
        "description": (
            "Porcentaje de personas de 20 a 29 años que están poniendo en marcha un negocio "
            "o tienen uno de menos de 42 meses.",
            "Percentage of people aged 20-29 who are starting a business or own one that is "
            "less than 42 months old."),
        "measurementMethod": (
            "Calculada por el grupo desde los microdatos por persona de la encuesta GEM APS, "
            "ponderada: Σ(peso × TEA) ÷ Σ(peso) × 100.",
            "Computed by the team from the GEM APS individual-level microdata, weighted: "
            "Σ(weight × TEA) ÷ Σ(weight) × 100."),
    },
    "pobreza_asalariados": {
        "name": ("Riesgo de pobreza de los asalariados de 20 a 29 años",
                 "In-work at-risk-of-poverty rate of employees, aged 20-29"),
        "description": (
            "Porcentaje de asalariados de 20 a 29 años cuya renta equivalente del hogar está "
            "por debajo del 60 % de la mediana de su país.",
            "Percentage of employees aged 20-29 whose equivalised household income is below "
            "60 % of the national median."),
        "measurementMethod": (
            "Eurostat, tabla ilc_iw01 (encuesta EU-SILC).",
            "Eurostat, table ilc_iw01 (EU-SILC survey)."),
    },
    "pobreza_autonomos": {
        "name": ("Riesgo de pobreza de los autónomos de 20 a 29 años",
                 "In-work at-risk-of-poverty rate of the self-employed, aged 20-29"),
        "description": (
            "Porcentaje de autónomos de 20 a 29 años cuya renta equivalente del hogar está "
            "por debajo del 60 % de la mediana de su país.",
            "Percentage of self-employed people aged 20-29 whose equivalised household "
            "income is below 60 % of the national median."),
        "measurementMethod": (
            "Eurostat, tabla ilc_iw01 (encuesta EU-SILC).",
            "Eurostat, table ilc_iw01 (EU-SILC survey)."),
    },
}


def poco_fiable(fila, medida):
    """Dice si el valor de una medida lleva la marca «u» de Eurostat.

    La tasa no tiene columna propia: hereda la marca de autonomos_miles o de
    ocupados_miles (pregunta P-A). El GEM no da marca de fiabilidad.
    """
    if medida == "tasa_autoempleo":
        return "no" in (fila["autonomos_miles_fiable"], fila["ocupados_miles_fiable"])
    if medida.startswith("pobreza_"):
        return fila[medida + "_fiable"] == "no"
    return False


g = Graph()
g.bind("schema", SCHEMA)
g.bind("owl", OWL)
g.bind("wd", WD)
g.bind("pais", PAIS)
g.bind("var", VAR)
g.bind("obs", OBS)
g.bind("marca", MARCA)

# 1 · Países. La fila EU27 (es_agregado = si) no crea Country: sus
# observaciones van a wd:Q458. Capital y coordenadas no se pasan, porque
# las da Wikidata a través de owl:sameAs.
destino = {}  # código del CSV → URI a la que apuntan sus observaciones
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
        g.add((pais, SCHEMA.identifier, Literal(fila["pais"])))
        # Grecia es GR en ISO y EL en Eurostat: se guardan los dos
        if fila["codigo_eurostat"] != fila["pais"]:
            g.add((pais, SCHEMA.identifier, Literal(fila["codigo_eurostat"])))
        g.add((pais, OWL.sameAs, WD[fila["id_wikidata"]]))

# 2 · Variables, con nombre, descripción y método en los dos idiomas
for medida, textos in VARIABLES.items():
    var = VAR[medida]
    g.add((var, RDF.type, SCHEMA.StatisticalVariable))
    for propiedad, (es, en) in textos.items():
        g.add((var, SCHEMA[propiedad], Literal(es, lang="es")))
        g.add((var, SCHEMA[propiedad], Literal(en, lang="en")))

# La marca de poco fiable es un único PropertyValue que comparten todas las
# observaciones marcadas
marca = MARCA.poco_fiable
g.add((marca, RDF.type, SCHEMA.PropertyValue))
g.add((marca, SCHEMA.name, Literal("fiable")))
g.add((marca, SCHEMA.value, Literal(False)))

# 3 · Observaciones: una por cada celda con valor del perfil joven. La edad
# no se repite en cada observación porque ya va en la variable.
with open(EMPRENDIMIENTO, encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        if fila["grupo_edad"] != "joven":
            continue
        for medida in VARIABLES:
            if not fila[medida]:  # celda vacía: no hay observación
                continue
            obs = OBS[f"{fila['pais']}-{fila['anio']}-{fila['sexo']}-joven-{medida}"]
            g.add((obs, RDF.type, SCHEMA.Observation))
            g.add((obs, SCHEMA.variableMeasured, VAR[medida]))
            g.add((obs, SCHEMA.observationAbout, destino[fila["pais"]]))
            g.add((obs, SCHEMA.observationDate, Literal(fila["anio"], datatype=XSD.gYear)))
            if SEXO[fila["sexo"]] is not None:
                g.add((obs, SCHEMA.measurementQualifier, SEXO[fila["sexo"]]))
            # Decimal y no float, para que el .ttl guarde el número tal cual
            # viene en el CSV (4.77 y no 4.77e+00)
            g.add((obs, SCHEMA.value, Literal(Decimal(fila[medida]))))
            g.add((obs, SCHEMA.unitText, Literal("%")))
            if poco_fiable(fila, medida):
                g.add((obs, SCHEMA.additionalProperty, marca))

SALIDA.parent.mkdir(exist_ok=True)
g.serialize(SALIDA, format="turtle")
print(f"{SALIDA.relative_to(R)}: {len(g)} tripletas")
