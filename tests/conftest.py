"""Fixtures compartidas por todas las pruebas.

- app               aplicación Flask con una base de datos NUEVA para cada prueba (datos de ejemplo).
- cliente           cliente HTTP sin sesión iniciada.
- cliente_admin     cliente con sesión iniciada como admin      (rol ADMIN).
- cliente_bodega    cliente con sesión iniciada como bodega     (rol BODEGUERO).
- cliente_ventas    cliente con sesión iniciada como ventas     (rol VENDEDOR).
- iniciar_sesion    función auxiliar: iniciar_sesion(cliente, usuario, clave) devuelve la respuesta

Los errores internos llegan como respuestas HTTP 500 (igual que en producción) y no como
excepciones de Python.
"""
import shutil

import pytest

from app import crear_app
from app.db import conectar
from app.semilla import poblar


@pytest.fixture(scope="session")
def _base_de_datos(tmp_path_factory):
    ruta = tmp_path_factory.mktemp("bd") / "base.db"
    conexion = conectar(str(ruta))
    poblar(conexion, dias_historial=20)
    conexion.close()
    return ruta


@pytest.fixture
def app(_base_de_datos, tmp_path):
    ruta = tmp_path / "prueba.db"
    shutil.copy(_base_de_datos, ruta)
    return crear_app({"DATABASE": str(ruta), "TESTING": True, "PROPAGATE_EXCEPTIONS": False})


@pytest.fixture
def cliente(app):
    return app.test_client()


def _iniciar_sesion(cliente, usuario, clave):
    return cliente.post("/api/sesion", json={"usuario": usuario, "clave": clave})


@pytest.fixture
def iniciar_sesion():
    return _iniciar_sesion


def _con_sesion(app, usuario, clave):
    cliente = app.test_client()
    assert _iniciar_sesion(cliente, usuario, clave).status_code == 200
    return cliente


@pytest.fixture
def cliente_admin(app):
    return _con_sesion(app, "admin", "Admin#2024")


@pytest.fixture
def cliente_bodega(app):
    return _con_sesion(app, "bodega", "Bodega#2024")


@pytest.fixture
def cliente_ventas(app):
    return _con_sesion(app, "ventas", "Ventas#2024")
