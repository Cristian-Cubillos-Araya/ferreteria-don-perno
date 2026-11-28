"""Punto de entrada de los contenedores.

  python herramientas/iniciar.py servidor         prepara la app, crea la BD y levanta el servidor web
  python herramientas/iniciar.py ejecutar CMD...  prepara la app y ejecuta CMD (pytest, behave, mutmut, etc.)
  python herramientas/iniciar.py materializar     solo prepara la carpeta app/

La carpeta app/ se genera a partir de su CODIGO, que se lee del archivo codigo.txt (o de la
variable de entorno CODIGO). Si app/ ya existe y corresponde al mismo código, NO se sobrescribe
(así se conservan sus cambios). Para regenerarla desde cero: borre la carpeta app/.
"""
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PAQUETE = Path(__file__).resolve().parent / "variantes.dat"
DESTINO = RAIZ / "app"
MARCA = DESTINO / ".variante"
PATRON = re.compile(r"D\W*P\W*([A-Z0-9]{4})\W*([A-Z0-9]{4})")
AYUDA = ("Abra el archivo codigo.txt (está en la carpeta del proyecto), escriba el código de su\n"
         "hoja de prueba y guárdelo. Debe quedar así:\n\n    CODIGO=DP-XXXX-XXXX")


def _salir(mensaje):
    borde = "=" * 72
    print(f"\n{borde}\n{mensaje}\n{borde}\n", file=sys.stderr, flush=True)
    sys.exit(1)


def _leer(ruta):
    """Lee un archivo de texto sin importar cómo se guardó (UTF-8, UTF-16 de PowerShell, ANSI)."""
    datos = ruta.read_bytes()
    if datos.startswith((b"\xff\xfe", b"\xfe\xff")):
        return datos.decode("utf-16", errors="ignore")
    if datos.startswith(b"\xef\xbb\xbf"):
        return datos[3:].decode("utf-8", errors="ignore")
    if b"\x00" in datos:
        return datos.decode("utf-16-le", errors="ignore")
    try:
        return datos.decode("utf-8")
    except UnicodeDecodeError:
        return datos.decode("latin-1")


def _buscar_codigo(texto):
    m = PATRON.search(texto.upper())
    return f"DP-{m.group(1)}-{m.group(2)}" if m else ""


def _codigo():
    """Busca el código en la variable CODIGO, en codigo.txt (o codigo.txt.txt, CODIGO.TXT...) o en .env."""
    if os.environ.get("CODIGO", "").strip():
        return _buscar_codigo(os.environ["CODIGO"]), "la variable CODIGO"
    candidatos = sorted(p for p in RAIZ.iterdir() if p.is_file() and p.name.lower().startswith("codigo"))
    candidatos += [p for p in (RAIZ / ".env", RAIZ / ".env.txt") if p.is_file()]
    for ruta in candidatos:
        codigo = _buscar_codigo(_leer(ruta))
        if codigo:
            return codigo, ruta.name
    if candidatos:
        return "", candidatos[0].name
    return "", None


def _derivar(codigo, paquete):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=64, salt=base64.b64decode(paquete["sal"]),
                     iterations=paquete["iteraciones"])
    material = kdf.derive(codigo.encode())
    return base64.urlsafe_b64encode(material[:32]), material[32:].hex()


def materializar():
    codigo, origen = _codigo()
    if not codigo:
        if origen:
            _salir(f"En {origen} no hay un código válido.\n\n{AYUDA}")
        _salir(f"Falta su CODIGO.\n\n{AYUDA}")
    paquete = json.loads(PAQUETE.read_text(encoding="utf-8"))
    clave, identificador = _derivar(codigo, paquete)
    if MARCA.exists() and MARCA.read_text().strip() == identificador:
        return
    token = paquete["entradas"].get(identificador)
    if token is None:
        _salir(f"El código {codigo} (leído de {origen}) no es válido.\n"
               "Revise que esté escrito igual que en su hoja de prueba.")

    from cryptography.fernet import Fernet

    archivos = json.loads(zlib.decompress(Fernet(clave).decrypt(token.encode())))
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    for relativa, contenido in archivos.items():
        ruta = RAIZ / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(contenido, encoding="utf-8", newline="\n")
    MARCA.write_text(identificador)
    print(f"Aplicación preparada en app/ para el código {codigo}", flush=True)


def servidor():
    materializar()
    # La base de datos vive dentro del contenedor y se recrea en cada arranque.
    ruta_bd = os.environ.setdefault("RUTA_BD", "/tmp/ferreteria/ferreteria.db")
    subprocess.run([sys.executable, "-m", "app.semilla", "--ruta", ruta_bd], cwd=RAIZ, check=True)
    puerto = os.environ.get("PUERTO", "8000")
    print(f"\n  >>> Abra http://localhost:{puerto} en su navegador (usuario admin / clave Admin#2024)\n", flush=True)
    os.chdir(RAIZ)
    os.execvp("gunicorn", ["gunicorn", "--workers", "2", "--bind", "0.0.0.0:8000", "--access-logfile", "-",
                           "app:crear_app()"])


def ejecutar(comando):
    materializar()
    if not comando:
        comando = ["pytest"]
    os.chdir(RAIZ)
    os.execvp(comando[0], comando)


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else "materializar"
    if accion == "servidor":
        servidor()
    elif accion == "ejecutar":
        ejecutar(sys.argv[2:])
    else:
        materializar()
