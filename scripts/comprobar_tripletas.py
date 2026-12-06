"""Comprueba tripletas/emprendimiento.ttl contra el contrato del A5 (C1 a C16).

Cada comprobación es una consulta SPARQL sobre el .ttl, como en el cuaderno
del profesor (exploringSPARQL-MHN.ipynb). Lo esperado sale de la guía del A5
(apartado 5), contado en datos/unificado/emprendimiento.csv el 27/11.

Regla de oro: este programa no se toca para que pase el generador. Si una
cifra no cuadra, se arregla el generador o se discute el contrato en grupo.

Revisión del 03/12: C8, C9 y C11 ya no solo cuentan, sino que comparan con
los CSV (datos/limpios/territorio.csv y datos/unificado/emprendimiento.csv),
y C13 mira los dos idiomas de las variables (pregunta P-C).
Segunda revisión (Germán, 03/12): C13 recorre todas las variables y todos los
países, C14 mira la unidad y C15 los tipos de dato del año y del valor.
Cambio del contrato acordado en grupo (04/12, D86): entra el schema:Dataset con
sus autores (Person) y organizaciones (Organization). Cambian C2, C3 y C4, C13
mira también el Dataset y C16 comprueba cómo se enlaza con lo demás.

Uso, desde la raíz del repositorio (necesita rdflib, pip install rdflib):
  python3 scripts/comprobar_tripletas.py [otro.ttl]
Sin argumento comprueba tripletas/emprendimiento.ttl.
Devuelve 0 si pasa todo y 1 si algo falla.
"""
import csv
import sys
from pathlib import Path

from rdflib import Graph

R = Path(__file__).resolve().parent.parent
TTL = Path(sys.argv[1]) if len(sys.argv) > 1 else R / "tripletas" / "emprendimiento.ttl"
TERRITORIO = R / "datos" / "limpios" / "territorio.csv"
EMPRENDIMIENTO = R / "datos" / "unificado" / "emprendimiento.csv"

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
                "http://www.w3.org/1999/02/22-rdf-syntax-ns#", BASE + "variable/",
                BASE + "pais/"):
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
          sorted({"Country", "StatisticalVariable", "Observation", "PropertyValue",
                  "Dataset", "Person", "Organization"}))

# C3 · Propiedades distintas
props = {corto(p) for (p,) in consulta(g, "SELECT DISTINCT ?p WHERE { ?s ?p ?o }")}
comprobar("C3", "propiedades", sorted(props), sorted({
    "type", "name", "identifier", "sameAs", "description", "measurementMethod",
    "variableMeasured", "observationAbout", "observationDate",
    "measurementQualifier", "value", "unitText", "additionalProperty",
    "url", "license", "temporalCoverage", "publisher", "sourceOrganization",
    "creator", "affiliation", "spatialCoverage"}))

# C4 · Recursos de cada clase
por_clase = dict(consulta(g, """
    SELECT ?c (COUNT(DISTINCT ?s) AS ?n) WHERE { ?s a ?c } GROUP BY ?c"""))
comprobar("C4", "recursos por clase", {corto(c): int(n) for c, n in por_clase.items()},
          {"Country": 10, "StatisticalVariable": 4, "Observation": 1215, "PropertyValue": 1,
           "Dataset": 1, "Person": 4, "Organization": 3})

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


# Lo que dice el CSV y lo que dice el .ttl, observación a observación, para
# que C8 y C11 no solo cuenten. Cada observación se identifica por
# (destino, año, sexo, medida): destino es el código del país o wd:Q458 para
# la UE-27, y sexo es Male, Female o None (el total va sin marca).
SEXO = {"hombre": "Male", "mujer": "Female", "total": None}
MEDIDAS = ("tasa_autoempleo", "tea_calculada", "pobreza_asalariados", "pobreza_autonomos")


def poco_fiable(fila, medida):
    """Regla de la marca (D77 y P-A): la tasa hereda la de sus dos ingredientes."""
    if medida == "tasa_autoempleo":
        return "no" in (fila["autonomos_miles_fiable"], fila["ocupados_miles_fiable"])
    if medida.startswith("pobreza_"):
        return fila[medida + "_fiable"] == "no"
    return False  # tea_calculada: el GEM no da marca


esperado = {}
with open(EMPRENDIMIENTO, encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        if fila["grupo_edad"] != "joven":
            continue
        destino = "wd:Q458" if fila["pais"] == "EU27" else fila["pais"]
        for medida in MEDIDAS:
            if fila[medida]:
                clave = (destino, fila["anio"], SEXO[fila["sexo"]], medida)
                esperado[clave] = (float(fila[medida]), poco_fiable(fila, medida))

obtenido, repetidas = {}, []
for d, v, fecha, valor_, q, m in consulta(g, """
    SELECT ?d ?v ?f ?valor ?q ?m WHERE {
      ?o a schema:Observation ; schema:observationAbout ?d ;
         schema:variableMeasured ?v ; schema:observationDate ?f ; schema:value ?valor .
      OPTIONAL { ?o schema:measurementQualifier ?q }
      OPTIONAL { ?o schema:additionalProperty ?m .
                 ?m schema:name "fiable" ; schema:value false } }"""):
    destino = "wd:Q458" if d == "http://www.wikidata.org/entity/Q458" else d.removeprefix(BASE + "pais/")
    clave = (destino, fecha, corto(q) if q != "None" else None, corto(v))
    if clave in obtenido:
        repetidas.append(clave)
    obtenido[clave] = (float(valor_), m != "None")


def primeras(lista, n=5):
    """Para que un fallo no llene la pantalla: las n primeras y cuántas hay."""
    lista = sorted(lista, key=str)
    return lista[:n] + ([f"… y {len(lista) - n} más"] if len(lista) > n else [])


# C8 · Además de cuántas, cuáles: las marcadas tienen que ser justo las que el
# CSV dice que son poco fiables.
marcas_esperadas = {c for c, (_, pf) in esperado.items() if pf}
marcas_obtenidas = {c for c, (_, pf) in obtenido.items() if pf}
comprobar("C8", "marcas que no cuadran con el CSV",
          primeras(marcas_obtenidas ^ marcas_esperadas), [])

# C9 · owl:sameAs: no basta con que haya 10, cada país tiene que apuntar a su
# id_wikidata de territorio.csv (D43: Países Bajos es Q55, no Q29999).
# La UE-27 (es_agregado = si) no es un Country y se deja fuera (D76).
with open(TERRITORIO, encoding="utf-8") as f:
    sameas_esperado = {(fila["pais"], fila["id_wikidata"])
                       for fila in csv.DictReader(f) if fila["es_agregado"] == "no"}
sameas_obtenido = {(s.removeprefix(BASE + "pais/"), o.removeprefix("http://www.wikidata.org/entity/"))
                   for s, o in consulta(g, "SELECT ?s ?o WHERE { ?s owl:sameAs ?o }")}
comprobar("C9", "owl:sameAs", len(sameas_obtenido), 10)
comprobar("C9", "owl:sameAs que no cuadran con territorio.csv",
          sorted(sameas_obtenido ^ sameas_esperado), [])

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

# C11 · Y los 1.215 valores, uno a uno, frente al CSV
comprobar("C11", "observaciones repetidas en el .ttl", primeras(repetidas), [])
comprobar("C11", "observaciones del CSV que faltan en el .ttl",
          primeras(esperado.keys() - obtenido.keys()), [])
comprobar("C11", "observaciones del .ttl que no están en el CSV",
          primeras(obtenido.keys() - esperado.keys()), [])
comprobar("C11", "valores distintos del CSV",
          primeras(c for c in esperado.keys() & obtenido.keys()
                   if esperado[c][0] != obtenido[c][0]), [])

# C13 · Todo bien descrito en español y en inglés (P-C y criterio «bien
# descrito» de Gustavo). Se recorren TODOS los recursos de la clase, no solo
# los que ya tienen algún texto (revisión de Germán del 03/12).
def sin_idioma(clase, propiedades):
    """Los (recurso, propiedad, idioma) que faltan entre @es y @en."""
    recursos = [r for (r,) in consulta(g, f"SELECT ?r WHERE {{ ?r a schema:{clase} }}")]
    hay = set(consulta(g, f"""
        SELECT ?r ?p (LANG(?t) AS ?l) WHERE {{ ?r a schema:{clase} ; ?p ?t }}"""))
    return [(corto(r).removeprefix(BASE + "pais/"), p, l)
            for r in recursos for p in propiedades for l in ("es", "en")
            if (r, "https://schema.org/" + p, l) not in hay]


comprobar("C13", "variables sin name, description o measurementMethod en @es y @en",
          primeras(sin_idioma("StatisticalVariable", ("name", "description", "measurementMethod"))), [])
comprobar("C13", "países sin name en @es y @en", primeras(sin_idioma("Country", ("name",))), [])
comprobar("C13", "conjunto sin name o description en @es y @en",
          primeras(sin_idioma("Dataset", ("name", "description"))), [])

# C14 · La unidad de todas las observaciones es "%" (las 4 medidas son porcentajes)
unidades = dict(consulta(g, """
    SELECT ?u (COUNT(?o) AS ?n) WHERE {
      ?o a schema:Observation . OPTIONAL { ?o schema:unitText ?u }
      } GROUP BY ?u"""))
comprobar("C14", "unidades de las observaciones", {u: int(n) for u, n in unidades.items()}, {"%": 1215})

# C15 · Tipos de dato: el año es xsd:gYear (P-B) y el valor es un número xsd:decimal
tipos = dict(consulta(g, """
    SELECT ?t (COUNT(?f) AS ?n) WHERE {
      ?o a schema:Observation ; schema:observationDate ?f . BIND(DATATYPE(?f) AS ?t)
      } GROUP BY ?t"""))
comprobar("C15", "tipo de observationDate", {corto(t): int(n) for t, n in tipos.items()},
          {"http://www.w3.org/2001/XMLSchema#gYear": 1215})
tipos = dict(consulta(g, """
    SELECT ?t (COUNT(?v) AS ?n) WHERE {
      ?o a schema:Observation ; schema:value ?v . BIND(DATATYPE(?v) AS ?t)
      } GROUP BY ?t"""))
comprobar("C15", "tipo de value", {corto(t): int(n) for t, n in tipos.items()},
          {"http://www.w3.org/2001/XMLSchema#decimal": 1215})

# C16 · El Dataset enlaza con lo demás (D86): mide las 4 variables, cubre
# todos los lugares de las observaciones, lo hacen 4 personas de la UA, lo
# publica la UA y sus fuentes son Eurostat y el GEM
def objetos(propiedad):
    return sorted(corto(o) for (o,) in consulta(g, f"""
        SELECT DISTINCT ?o WHERE {{ ?d a schema:Dataset ; schema:{propiedad} ?o }}"""))


comprobar("C16", "variables del conjunto", objetos("variableMeasured"),
          sorted(corto(v) for (v,) in consulta(g, "SELECT ?v WHERE { ?v a schema:StatisticalVariable }")))
comprobar("C16", "lugares del conjunto", objetos("spatialCoverage"),
          sorted(corto(d) for (d,) in consulta(g, """
              SELECT DISTINCT ?d WHERE { ?o a schema:Observation ; schema:observationAbout ?d }""")))
[(autores,)] = consulta(g, """
    SELECT (COUNT(DISTINCT ?p) AS ?n) WHERE {
      ?d a schema:Dataset ; schema:creator ?p ; schema:publisher ?ua .
      ?p a schema:Person ; schema:name ?nombre ; schema:affiliation ?ua .
      ?ua a schema:Organization }""")
comprobar("C16", "autores (Person) de la misma organización que publica", int(autores), 4)
comprobar("C16", "organizaciones fuente", sorted(n for (n,) in consulta(g, """
    SELECT ?n WHERE { ?d a schema:Dataset ; schema:sourceOrganization ?o .
                      ?o a schema:Organization ; schema:name ?n }""")),
          ["Eurostat", "Global Entrepreneurship Monitor (GEM)"])

# C12 · Tripletas totales: no hay cifra fija, se anota y se explica en la memoria
print(f"ℹ️  C12 tripletas totales: {len(g)}")

print("\nTodo cuadra." if not fallos else f"\n{fallos} comprobaciones no cuadran.")
sys.exit(1 if fallos else 0)
