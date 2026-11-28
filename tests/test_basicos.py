"""Suite de pruebas que entregó el equipo de desarrollo junto con la versión 1.0."""
from app.logica.inventario import estado_stock
from app.logica.pedidos import transicionar
from app.logica.precios import calcular_envio, descuento_por_volumen
from app.logica.validaciones import validar_rut, validar_sku


def test_descuento_sin_volumen():
    assert descuento_por_volumen(5) == 0


def test_descuento_volumen_medio():
    assert descuento_por_volumen(75) == 10


def test_envio_region_metropolitana():
    assert calcular_envio(10_000, "RM", False) == 3_990


def test_estado_stock_normal():
    assert estado_stock(100, 10) == "NORMAL"


def test_sku_valido():
    assert validar_sku("MAR-0042")


def test_rut_valido():
    assert validar_rut("12.345.678-5")


def test_confirmar_pedido():
    assert transicionar("BORRADOR", "confirmar") == "CONFIRMADO"


def test_login_admin(cliente, iniciar_sesion):
    assert iniciar_sesion(cliente, "admin", "Admin#2024").status_code == 200


def test_listar_productos(cliente_admin):
    respuesta = cliente_admin.get("/api/productos")
    assert respuesta.status_code == 200
    assert len(respuesta.json) > 0


def test_crear_pedido(cliente_ventas):
    respuesta = cliente_ventas.post("/api/pedidos", json={"cliente_rut": "12345678-5"})
    assert respuesta.status_code == 201
    assert respuesta.json["estado"] == "BORRADOR"
