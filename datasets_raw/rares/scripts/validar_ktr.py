"""Comprueba que cada .ktr de pentaho/ lee todas las filas de su fichero, sin errores.

Ejecuta cada transformación con pan.sh y compara, paso a paso, las filas que escribe Pentaho
con las que cuenta Python en el fichero de origen.
Uso (desde datasets_raw/rares):  python3 scripts/validar_ktr.py [f0_explorar_ine.ktr ...]
Sin argumentos valida todos. Si pan.sh no está en ~/Aplicaciones/Pentaho, usar PENTAHO_PAN=/ruta/pan.sh
"""
import csv, io, os, re, subprocess, sys, xml.etree.ElementTree as ET
from pathlib import Path

R = Path(__file__).resolve().parent.parent
P = R / "pentaho"
PAN = Path(os.environ.get("PENTAHO_PAN", Path.home() / "Aplicaciones/Pentaho/data-integration/pan.sh"))

def filas_reales(rel, sep, enc, saltar_lineas):
    """Filas de datos no vacías, sin contar las líneas de título ni la cabecera."""
    lineas = (R / rel).read_text(encoding=enc).splitlines()[saltar_lineas:]
    registros = list(csv.reader(io.StringIO("\n".join(lineas) + "\n"), delimiter=sep))
    return sum(1 for r in registros[1:] if any(c.strip() for c in r))

def esperado_de(paso):
    tipo = paso.findtext("type")
    if tipo == "CsvInput":
        rel = paso.findtext("filename").split("/../", 1)[1]
        return filas_reales(rel, paso.findtext("separator"), "utf-8-sig", 0)
    if tipo == "TextFileInput":
        rel = paso.find("file").findtext("name").split("/../", 1)[1]
        enc = "latin-1" if paso.findtext("encoding") == "ISO-8859-1" else "utf-8-sig"
        # Líneas de título antes de la cabecera: 2 en la Seguridad Social y 4 en el Banco Mundial
        saltar = 2 if rel.startswith("seguridad_social") else 4
        return filas_reales(rel, paso.findtext("separator"), enc, saltar)
    return None  # Excel y pasos intermedios: solo se comprueba que no haya errores

todo_bien = True
for ktr in sys.argv[1:] or sorted(p.name for p in P.glob("*.ktr")):
    pasos = {p.findtext("name"): esperado_de(p) for p in ET.parse(P / ktr).getroot().iter("step")}
    salida = subprocess.run([str(PAN), f"-file={P / ktr}", "-level=Basic"],
                            capture_output=True, text=True, timeout=1800).stdout
    hechos = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in re.finditer(
        r" - (\S+)\.0 - Finished processing \(I=\d+, O=\d+, R=\d+, W=(\d+), U=\d+, E=(\d+)\)", salida)}
    for nombre, esperado in pasos.items():
        escritas, errores = hechos.get(nombre, (None, None))
        bien = escritas is not None and errores == 0 and (esperado is None or escritas == esperado)
        todo_bien &= bien
        print(f"{'OK ' if bien else 'MAL'}  {ktr:36} {nombre:50} pentaho={escritas}  fichero={esperado}  errores={errores}")
print("\nTODO CUADRA" if todo_bien else "\nHAY FALLOS")
sys.exit(0 if todo_bien else 1)
