#!/usr/bin/env bash
# Exporta del GEM la encuesta a expertos (NES), con todos los países, años e indicadores.
# Es el mismo botón «Export» de https://www.gemconsortium.org/data/key-nes
# Uso: bash scripts/descargar_gem_nes.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/gem_nes"
WEB="https://www.gemconsortium.org/data/key-nes"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DESTINO"

# La web pide un token de sesión, así que primero se abre la página con cookies
curl -sL -A "Mozilla/5.0" -c "$TMP/cj" -b "$TMP/cj" -o "$TMP/pagina.html" "$WEB"

# Se marcan todas las casillas del formulario (países, años e indicadores)
python3 -I - "$TMP/pagina.html" > "$TMP/post.txt" <<'PY'
import re, sys, urllib.parse
html = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
form = re.search(r'<form[^>]*key-nes/export.*?</form>', html, re.S).group(0)
pares = []
for inp in re.findall(r'<input[^>]*>', form):
    n, v = re.search(r'name="([^"]+)"', inp), re.search(r'value="([^"]*)"', inp)
    if n and v and n.group(1) != "ot[]":
        pares.append((n.group(1), v.group(1)))
print(urllib.parse.urlencode(pares))
PY

curl -sL -A "Mozilla/5.0" -c "$TMP/cj" -b "$TMP/cj" -e "$WEB" --data @"$TMP/post.txt" \
  -o "$DESTINO/gem_nes_expertos_pais.csv" "$WEB/export"
echo "OK gem_nes_expertos_pais.csv $(wc -l < "$DESTINO/gem_nes_expertos_pais.csv") filas"
