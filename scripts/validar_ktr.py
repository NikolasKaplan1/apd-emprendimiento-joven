"""Comprueba que cada .ktr de pentaho/ lee todas las filas de su fichero, sin errores.

Ejecuta cada transformación con pan.sh y compara, paso a paso, las filas que escribe Pentaho
con las que cuenta Python en el fichero de origen.
Uso (desde la raíz del repositorio):  python3 scripts/validar_ktr.py [f0_explorar_ine.ktr ...]
Sin argumentos valida todos los de pentaho/ y sus subcarpetas.
Si pan.sh no está en ~/Aplicaciones/Pentaho, usar PENTAHO_PAN=/ruta/pan.sh
"""
import csv, os, re, subprocess, sys, xml.etree.ElementTree as ET
from pathlib import Path

R = Path(__file__).resolve().parent.parent
P = R / "pentaho"
PAN = Path(os.environ.get("PENTAHO_PAN", Path.home() / "Aplicaciones/Pentaho/data-integration/pan.sh"))
csv.field_size_limit(sys.maxsize)

def ruta_real(ruta, ktr, parametros):
    """Sustituye las variables de Pentaho por su valor y devuelve la ruta absoluta."""
    for _ in range(3):  # un parámetro puede llevar dentro otra variable
        ruta = ruta.replace("${Internal.Entry.Current.Directory}", str(ktr.parent))
        for nombre, valor in parametros.items():
            ruta = ruta.replace("${" + nombre + "}", valor)
    return Path(os.path.normpath(ruta))

def filas_reales(fichero, sep, enc, saltar_lineas):
    """Filas de datos no vacías, sin contar las líneas de título ni la cabecera. Lee en streaming."""
    with open(fichero, encoding=enc, newline="") as f:
        for _ in range(saltar_lineas):
            f.readline()
        lector = csv.reader(f, delimiter=sep)
        next(lector, None)
        return sum(1 for r in lector if any(c.strip() for c in r))

def esperado_de(paso, ktr, parametros):
    tipo = paso.findtext("type")
    if tipo.lower() == "csvinput":
        fichero = ruta_real(paso.findtext("filename"), ktr, parametros)
        return filas_reales(fichero, paso.findtext("separator"), "utf-8-sig", 0)
    if tipo == "TextFileInput":
        fichero = ruta_real(paso.find("file").findtext("name"), ktr, parametros)
        enc = "latin-1" if paso.findtext("encoding") == "ISO-8859-1" else "utf-8-sig"
        # Líneas de título antes de la cabecera: 2 en la Seguridad Social y 4 en el Banco Mundial
        saltar = 2 if "seguridad_social" in fichero.parts else 4
        return filas_reales(fichero, paso.findtext("separator"), enc, saltar)
    return None  # Excel y pasos intermedios: solo se comprueba que no haya errores

# f3_cargar_staging y f4_cargar_almacen escriben en MySQL. No son lecturas que se
# puedan comprobar aquí, y f4 sola, sin vaciar antes el almacén, duplicaría las
# dimensiones. Se comprueban con SELECT COUNT(*) (ver pentaho/evidencias/f3.md)
todos = sorted(k for k in P.rglob("*.ktr") if not k.name.startswith(("f3_", "f4_")))
elegidos = [k for k in todos if not sys.argv[1:] or k.name in sys.argv[1:]]
# Un nombre mal escrito no se puede quedar sin validar y dar «TODO CUADRA»
faltan = set(sys.argv[1:]) - {k.name for k in todos}
if faltan:
    sys.exit(f"No encuentro en pentaho/ (o es f3 o f4, que no se validan aquí): {', '.join(sorted(faltan))}")
if not elegidos:
    sys.exit("No hay ningún .ktr que validar")
if not PAN.is_file():
    sys.exit(f"No encuentro pan.sh en {PAN}. Pon su ruta en PENTAHO_PAN")
todo_bien = True
for ktr in elegidos:
    raiz = ET.parse(ktr).getroot()
    parametros = {p.findtext("name"): p.findtext("default_value") or ""
                  for p in raiz.findall("info/parameters/parameter")}
    pasos = {p.findtext("name"): esperado_de(p, ktr, parametros) for p in raiz.iter("step")}
    salida = subprocess.run([str(PAN), f"-file={ktr}", "-level=Basic"],
                            capture_output=True, text=True, errors="replace", timeout=1800).stdout
    # Pentaho escribe el resumen en el idioma de cada ordenador: se aceptan inglés y español.
    hechos = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in re.finditer(
        r" - (.+?)\.0 - (?:Finished processing|Procesamiento finalizado)"
        r" \(I=\d+, O=\d+, R=\d+, W=(\d+), U=\d+, E=(\d+)\)", salida)}
    # Un paso que no recibe ninguna fila (la salida de errores de un validador sin errores)
    # no escribe ese resumen, solo «ended successfully, processed 0 lines».
    for m in re.finditer(r" - (?:Step (.+?)\.0 ended successfully, processed 0 lines"
                         r"|Los procesos (.+?)\.0 han finalizado correctamente, se han procesado 0 l)", salida):
        hechos.setdefault(m.group(1) or m.group(2), (0, 0))
    for nombre, esperado in pasos.items():
        escritas, errores = hechos.get(nombre, (None, None))
        bien = escritas is not None and errores == 0 and (esperado is None or escritas == esperado)
        todo_bien &= bien
        print(f"{'OK ' if bien else 'MAL'}  {ktr.name:36} {nombre:50} pentaho={escritas}  fichero={esperado}  errores={errores}")
print("\nTODO CUADRA" if todo_bien else "\nHAY FALLOS")
sys.exit(0 if todo_bien else 1)
