#!/usr/bin/env bash
# Consulta a Wikidata (SPARQL) los países de Europa con sus códigos y datos básicos.
# Sirve de tabla de referencia para cruzar fuentes (ES, ESP, Spain, EL/GR…) y para enriquecer.
# Uso: bash scripts/descargar_wikidata_paises.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/wikidata"
mkdir -p "$DESTINO"

read -r -d '' CONSULTA <<'SPARQL' || true
SELECT DISTINCT ?pais ?nombre_es ?nombre_en ?iso2 ?iso3 ?ue ?euro ?capital_es ?poblacion ?superficie_km2 ?coord WHERE {
  # «Estado soberano» o «país». Con solo el primero faltan Dinamarca y Países Bajos
  VALUES ?tipo { wd:Q3624078 wd:Q6256 }
  ?pais wdt:P31 ?tipo; wdt:P30 wd:Q46; wdt:P297 ?iso2; wdt:P298 ?iso3.
  FILTER NOT EXISTS { ?pais wdt:P576 ?disuelto }
  # Solo pertenencias a la UE sin fecha de fin. Si no, Reino Unido sale como miembro
  # (con BIND(EXISTS{…}) el motor de Wikidata devuelve siempre false, por eso va con OPTIONAL)
  OPTIONAL { ?pais p:P463 ?m. ?m ps:P463 wd:Q458. FILTER NOT EXISTS { ?m pq:P582 ?fin } BIND(true AS ?ue0) }
  BIND(COALESCE(?ue0, false) AS ?ue)
  BIND(EXISTS { ?pais wdt:P38 wd:Q4916 } AS ?euro)
  OPTIONAL { ?pais wdt:P36 ?capital. ?capital rdfs:label ?capital_es. FILTER(LANG(?capital_es) = "es") }
  OPTIONAL { ?pais wdt:P1082 ?poblacion }
  OPTIONAL { ?pais wdt:P2046 ?superficie_km2 }
  OPTIONAL { ?pais wdt:P625 ?coord }
  ?pais rdfs:label ?nombre_es. FILTER(LANG(?nombre_es) = "es")
  ?pais rdfs:label ?nombre_en. FILTER(LANG(?nombre_en) = "en")
}
ORDER BY ?iso2
SPARQL

curl -sfG -m 120 -H "Accept: text/csv" -A "apd-emprendimiento-joven/1.0 (proyecto universitario)" \
  --data-urlencode "query=$CONSULTA" -o "$DESTINO/paises_europa.csv" https://query.wikidata.org/sparql
echo "OK paises_europa.csv $(($(wc -l < "$DESTINO/paises_europa.csv") - 1)) filas"
