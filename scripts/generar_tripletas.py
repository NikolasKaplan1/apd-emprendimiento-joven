"""Genera tripletas/emprendimiento.ttl a partir de los CSV del repo (A5).

Pasa el perfil joven (20-29) y 4 medidas a RDF con schema.org (D76 y D77):
  - 10 países (schema:Country) enlazados con Wikidata con owl:sameAs;
  - 4 variables (schema:StatisticalVariable) descritas en español e inglés;
  - 1 marca de «poco fiable» (schema:PropertyValue);
  - 1.215 observaciones (schema:Observation).

Uso, desde la raíz del repositorio:
  .venv/bin/python scripts/generar_tripletas.py
Se comprueba con scripts/comprobar_tripletas.py.
"""
import csv
from decimal import Decimal
from pathlib import Path

from rdflib import OWL, RDF, XSD, Graph, Literal, Namespace

R = Path(__file__).resolve().parent.parent
TERRITORIO = R / "datos" / "limpios" / "territorio.csv"
EMPRENDIMIENTO = R / "datos" / "unificado" / "emprendimiento.csv"
SALIDA = R / "tripletas" / "emprendimiento.ttl"

# Prefijos: uno por tipo de recurso, porque en Turtle lo que va detrás del
# prefijo no puede llevar «/» (id:pais/ES no vale, pais:ES sí).
BASE = "https://github.com/NikolasKaplan1/apd-emprendimiento-joven/id/"
SCHEMA = Namespace("https://schema.org/")
WD = Namespace("http://www.wikidata.org/entity/")
PAIS = Namespace(BASE + "pais/")
VAR = Namespace(BASE + "variable/")
OBS = Namespace(BASE + "observacion/")
MARCA = Namespace(BASE + "marca/")

g = Graph()
for prefijo, espacio in (("schema", SCHEMA), ("owl", OWL), ("wd", WD), ("pais", PAIS),
                         ("var", VAR), ("obs", OBS), ("marca", MARCA)):
    g.bind(prefijo, espacio)


# --- Parte 1 · Los 10 países ------------------------------------------------
# La UE-27 (es_agregado = si) no es un país: sus observaciones apuntan
# directamente a wd:Q458 y no se crea un Country para ella (D76).
with open(TERRITORIO, encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        if fila["es_agregado"] == "si":
            continue
        pais = PAIS[fila["pais"]]
        g.add((pais, RDF.type, SCHEMA.Country))
        g.add((pais, SCHEMA.identifier, Literal(fila["pais"])))
        g.add((pais, SCHEMA.name, Literal(fila["nombre_es"], lang="es")))
        g.add((pais, SCHEMA.name, Literal(fila["nombre_en"], lang="en")))
        g.add((pais, OWL.sameAs, WD[fila["id_wikidata"]]))


# --- Parte 2 · Las 4 variables --------------------------------------------
# La edad va en el nombre de la variable (D76): en el A5 todas son de 20-29.
# Textos sacados de docs/diccionario_medidas.md, en español y en inglés (P-C).
VARIABLES = {
    "tasa_autoempleo": {
        "name": ("Tasa de autoempleo, 20-29 años",
                 "Self-employment rate, aged 20-29"),
        "description": ("Porcentaje de ocupados de 20 a 29 años que trabajan por cuenta propia",
                        "Percentage of employed people aged 20-29 who are self-employed"),
        "measurementMethod": ("Autónomos ÷ ocupados × 100, redondeada a 2 decimales. "
                              "Eurostat yth_empl_040 (autónomos) y lfsa_egaps (ocupados)",
                              "Self-employed ÷ employed × 100, rounded to 2 decimals. "
                              "Eurostat yth_empl_040 (self-employed) and lfsa_egaps (employed)"),
    },
    "tea_calculada": {
        "name": ("Actividad emprendedora temprana (TEA), 20-29 años",
                 "Total early-stage Entrepreneurial Activity (TEA), aged 20-29"),
        "description": ("Porcentaje de personas de 20 a 29 años que están creando una empresa "
                        "o tienen una de menos de 42 meses",
                        "Percentage of people aged 20-29 who are starting a business "
                        "or own one younger than 42 months"),
        "measurementMethod": ("GEM, microdatos de la encuesta de población adulta (APS). "
                              "Media ponderada persona a persona: Σ(peso × TEA) ÷ Σ(peso) × 100",
                              "GEM Adult Population Survey (APS) microdata. "
                              "Weighted mean per person: Σ(weight × TEA) ÷ Σ(weight) × 100"),
    },
    "pobreza_asalariados": {
        "name": ("Riesgo de pobreza de los asalariados, 20-29 años",
                 "In-work at-risk-of-poverty rate of employees, aged 20-29"),
        "description": ("Porcentaje de asalariados de 20 a 29 años cuya renta equivalente del hogar "
                        "está por debajo del 60 % de la mediana de su país",
                        "Percentage of employees aged 20-29 whose equivalised household income "
                        "is below 60 % of the national median"),
        "measurementMethod": ("Eurostat ilc_iw01 (encuesta EU-SILC)",
                              "Eurostat ilc_iw01 (EU-SILC survey)"),
    },
    "pobreza_autonomos": {
        "name": ("Riesgo de pobreza de los autónomos, 20-29 años",
                 "In-work at-risk-of-poverty rate of the self-employed, aged 20-29"),
        "description": ("Porcentaje de autónomos de 20 a 29 años cuya renta equivalente del hogar "
                        "está por debajo del 60 % de la mediana de su país",
                        "Percentage of self-employed people aged 20-29 whose equivalised household "
                        "income is below 60 % of the national median"),
        "measurementMethod": ("Eurostat ilc_iw01 (encuesta EU-SILC)",
                              "Eurostat ilc_iw01 (EU-SILC survey)"),
    },
}

for codigo, textos in VARIABLES.items():
    variable = VAR[codigo]
    g.add((variable, RDF.type, SCHEMA.StatisticalVariable))
    g.add((variable, SCHEMA.identifier, Literal(codigo)))
    for propiedad, (es, en) in textos.items():
        g.add((variable, SCHEMA[propiedad], Literal(es, lang="es")))
        g.add((variable, SCHEMA[propiedad], Literal(en, lang="en")))


# --- Parte 3 · La marca de «poco fiable» ----------------------------------
# Un solo recurso que comparten todas las observaciones poco fiables (D77).
POCO_FIABLE = MARCA["poco_fiable"]
g.add((POCO_FIABLE, RDF.type, SCHEMA.PropertyValue))
g.add((POCO_FIABLE, SCHEMA.name, Literal("fiable")))
g.add((POCO_FIABLE, SCHEMA.value, Literal(False)))


# --- Parte 4 · Las observaciones ------------------------------------------
# Una por cada fila joven del CSV y cada una de las 4 medidas que tenga valor.
#   de quién → observationAbout: el país, o wd:Q458 para la UE-27 (D76)
#   qué      → variableMeasured: la variable (que ya lleva la edad)
#   cuándo   → observationDate: el año con xsd:gYear, sin inventar el día (P-B)
#   sexo     → measurementQualifier: schema:Male o schema:Female; el total va
#              sin marca, porque schema.org no tiene un valor «total»
#   cuánto   → value (número exacto, xsd:decimal) y unitText "%"
SEXO = {"hombre": SCHEMA.Male, "mujer": SCHEMA.Female, "total": None}


def poco_fiable(fila, medida):
    """¿Lleva el sello? (D77 y P-A: si un ingrediente está malo, la receta también)."""
    if medida == "tasa_autoempleo":
        return "no" in (fila["autonomos_miles_fiable"], fila["ocupados_miles_fiable"])
    if medida.startswith("pobreza_"):
        return fila[medida + "_fiable"] == "no"
    return False  # tea_calculada: el GEM no da marca de fiabilidad


with open(EMPRENDIMIENTO, encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        if fila["grupo_edad"] != "joven":
            continue
        destino = WD.Q458 if fila["pais"] == "EU27" else PAIS[fila["pais"]]
        for medida in VARIABLES:
            if not fila[medida]:  # hueco en el CSV: no hay observación
                continue
            obs = OBS[f"{fila['pais']}-{fila['anio']}-{fila['sexo']}-joven-{medida}"]  # patrón del apartado 4 de la guía
            g.add((obs, RDF.type, SCHEMA.Observation))
            g.add((obs, SCHEMA.observationAbout, destino))
            g.add((obs, SCHEMA.variableMeasured, VAR[medida]))
            g.add((obs, SCHEMA.observationDate, Literal(fila["anio"], datatype=XSD.gYear)))
            if SEXO[fila["sexo"]] is not None:
                g.add((obs, SCHEMA.measurementQualifier, SEXO[fila["sexo"]]))
            g.add((obs, SCHEMA.value, Literal(Decimal(fila[medida]))))
            g.add((obs, SCHEMA.unitText, Literal("%")))
            if poco_fiable(fila, medida):
                g.add((obs, SCHEMA.additionalProperty, POCO_FIABLE))


SALIDA.parent.mkdir(exist_ok=True)
g.serialize(SALIDA, format="turtle")
print(f"{len(g)} tripletas en {SALIDA.relative_to(R)}")
