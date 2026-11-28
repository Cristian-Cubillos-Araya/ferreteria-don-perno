"""Configuración de behave: cada escenario parte con una base de datos nueva."""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.getcwd())

from app import crear_app  # noqa: E402
from app.db import conectar  # noqa: E402
from app.semilla import poblar  # noqa: E402


def before_all(context):
    context.dir_temporal = tempfile.mkdtemp()
    context.base = os.path.join(context.dir_temporal, "base.db")
    conexion = conectar(context.base)
    poblar(conexion, dias_historial=20)
    conexion.close()


def before_scenario(context, scenario):
    ruta = os.path.join(context.dir_temporal, "escenario.db")
    shutil.copy(context.base, ruta)
    context.app = crear_app({"DATABASE": ruta, "TESTING": True, "PROPAGATE_EXCEPTIONS": False})
    context.cliente = context.app.test_client()
    context.respuesta = None


def after_all(context):
    shutil.rmtree(context.dir_temporal, ignore_errors=True)
