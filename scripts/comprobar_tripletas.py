"""Comprueba tripletas/emprendimiento.ttl contra el contrato del A5 (C1 a C12).

Cada comprobación es una consulta SPARQL sobre el .ttl, como en el cuaderno
del profesor (exploringSPARQL-MHN.ipynb). Lo esperado sale de la guía del A5
(apartado 5), contado en datos/unificado/emprendimiento.csv el 27/11.

Regla de oro: este programa no se toca para que pase el generador. Si una
cifra no cuadra, se arregla el generador o se discute el contrato en grupo.

Uso, desde la raíz del repositorio:
  .venv/bin/python scripts/comprobar_tripletas.py
Devuelve 0 si pasa todo y 1 si algo falla.
"""
import sys
from pathlib import Path

from rdflib import Graph

R = Path(__file__).resolve().parent.parent
TTL = R / "tripletas" / "emprendimiento.ttl"

# Pregunta P-A de la ronda 1: la tasa de autoempleo hereda la marca de poco
# fiable de autonomos_miles u ocupados_miles (así lo dice el diccionario de
# medidas). Si el grupo decide que no, aquí va 111.
MARCADAS_ESPERADAS = 157

PREFIJOS = """
PREFIX schema: <https://schema.org/>
PREFIX owl:    <http://www.w3.org/2002/07/owl#>
PREFIX rdf:    <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX wd:     <http://www.wikidata.org/entity/>
PREFIX xsd:    <http://www.w3.org/2001/XMLSchema#>
"""
BASE = "https://github.com/NikolasKaplan1/apd-emprendimiento-joven/id/"

fallos = 0


def consulta(g, texto):
    """Lanza una consulta SPARQL y devuelve las filas como tuplas de texto."""
    return [tuple(str(x) for x in fila) for fila in g.query(PREFIJOS + texto)]


def corto(uri):
    """Quita el espacio de nombres para que la salida se lea mejor."""
    for pre in ("https://schema.org/", "http://www.w3.org/2002/07/owl#",
                "http://www.w3.org/1999/02/22-rdf-syntax-ns#", BASE + "variable/"):
        if uri.startswith(pre):
            return uri[len(pre):]
    return uri


def comprobar(codigo, que, obtenido, esperado):
    """Compara y escribe una línea con ✅ o ❌."""
    global fallos
    ok = obtenido == esperado
    fallos += not ok
    print(f"{'✅' if ok else '❌'} {codigo} {que}: {obtenido}" + ("" if ok else f"  (esperado {esperado})"))


# C1 · El .ttl se carga con rdflib sin errores
g = Graph()
try:
    g.parse(TTL, format="turtle")
except Exception as e:  # cualquier error de lectura es un fallo de C1
    print(f"❌ C1 no se puede cargar {TTL}: {e}")
    sys.exit(1)
comprobar("C1", "se carga con rdflib", True, True)

# C2 · Clases distintas
clases = {corto(c) for (c,) in consulta(g, "SELECT DISTINCT ?c WHERE { ?s a ?c }")}
comprobar("C2", "clases", sorted(clases),
          sorted({"Country", "StatisticalVariable", "Observation", "PropertyValue"}))

# C3 · Propiedades distintas
props = {corto(p) for (p,) in consulta(g, "SELECT DISTINCT ?p WHERE { ?s ?p ?o }")}
comprobar("C3", "propiedades", sorted(props), sorted({
    "type", "name", "identifier", "sameAs", "description", "measurementMethod",
    "variableMeasured", "observationAbout", "observationDate",
    "measurementQualifier", "value", "unitText", "additionalProperty"}))

# C4 · Recursos de cada clase
por_clase = dict(consulta(g, """
    SELECT ?c (COUNT(DISTINCT ?s) AS ?n) WHERE { ?s a ?c } GROUP BY ?c"""))
comprobar("C4", "recursos por clase", {corto(c): int(n) for c, n in por_clase.items()},
          {"Country": 10, "StatisticalVariable": 4, "Observation": 1215, "PropertyValue": 1})

# C5 · Observaciones por variable
por_var = dict(consulta(g, """
    SELECT ?v (COUNT(?o) AS ?n) WHERE { ?o a schema:Observation ; schema:variableMeasured ?v }
    GROUP BY ?v"""))
comprobar("C5", "observaciones por variable", {corto(v): int(n) for v, n in por_var.items()},
          {"tasa_autoempleo": 358, "tea_calculada": 225,
           "pobreza_asalariados": 363, "pobreza_autonomos": 269})

# C6 · Observaciones por destino: un Country nuestro o la UE en Wikidata
# (rdflib no admite EXISTS dentro de SUM: se mira el tipo con OPTIONAL)
por_destino = dict(consulta(g, """
    SELECT ?tipo (COUNT(?o) AS ?n) WHERE {
      ?o a schema:Observation ; schema:observationAbout ?d .
      OPTIONAL { ?d a ?c }
      BIND(IF(?d = wd:Q458, "wd:Q458", COALESCE(STR(?c), "otro")) AS ?tipo)
    } GROUP BY ?tipo"""))
comprobar("C6", "observaciones por destino", {corto(t): int(n) for t, n in por_destino.items()},
          {"Country": 1132, "wd:Q458": 83})

# C7 · Observaciones por sexo (el total va sin measurementQualifier)
por_sexo = dict(consulta(g, """
    SELECT ?s (COUNT(?o) AS ?n) WHERE {
      ?o a schema:Observation .
      OPTIONAL { ?o schema:measurementQualifier ?q }
      BIND(COALESCE(STR(?q), "sin marca") AS ?s)
    } GROUP BY ?s"""))
comprobar("C7", "observaciones por sexo", {corto(s): int(n) for s, n in por_sexo.items()},
          {"Male": 408, "Female": 380, "sin marca": 427})

# C8 · Observaciones marcadas como poco fiables (apuntan a un PropertyValue
# con name "fiable" y value false)
[(marcadas,)] = consulta(g, """
    SELECT (COUNT(DISTINCT ?o) AS ?n) WHERE {
      ?o a schema:Observation ; schema:additionalProperty ?m .
      ?m a schema:PropertyValue ; schema:name "fiable" ; schema:value false }""")
comprobar("C8", "observaciones poco fiables", int(marcadas), MARCADAS_ESPERADAS)

# C9 · owl:sameAs
[(same,)] = consulta(g, "SELECT (COUNT(*) AS ?n) WHERE { ?s owl:sameAs ?o }")
comprobar("C9", "owl:sameAs", int(same), 10)

# C10 · Años
[(desde, hasta)] = consulta(g, """
    SELECT (MIN(?a) AS ?desde) (MAX(?a) AS ?hasta) WHERE {
      ?o a schema:Observation ; schema:observationDate ?f . BIND(STR(?f) AS ?a) }""")
comprobar("C10", "años", (desde, hasta), ("2015", "2025"))


# C11 · Valores sueltos frente al CSV
def valor(pais, anio, sexo, medida):
    filtro_sexo = (f"?o schema:measurementQualifier schema:{sexo} ." if sexo
                   else "FILTER NOT EXISTS { ?o schema:measurementQualifier ?q }")
    filas = consulta(g, f"""
        SELECT ?v WHERE {{
          ?o schema:observationAbout <{BASE}pais/{pais}> ;
             schema:variableMeasured <{BASE}variable/{medida}> ;
             schema:observationDate ?f ; schema:value ?v .
          FILTER(STR(?f) = "{anio}") {filtro_sexo} }}""")
    return [float(v) for (v,) in filas]


comprobar("C11", "ES 2022 mujer tasa_autoempleo", valor("ES", 2022, "Female", "tasa_autoempleo"), [4.77])
comprobar("C11", "ES 2024 total pobreza_autonomos", valor("ES", 2024, None, "pobreza_autonomos"), [22.7])
comprobar("C11", "ES 2024 total pobreza_asalariados", valor("ES", 2024, None, "pobreza_asalariados"), [8.3])

# C12 · Tripletas totales: no hay cifra fija, se anota y se explica en la memoria
print(f"ℹ️  C12 tripletas totales: {len(g)}")

print("\nTodo cuadra." if not fallos else f"\n{fallos} comprobaciones no cuadran.")
sys.exit(1 if fallos else 0)
