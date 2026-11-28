"""Pasos reutilizables. Agregue sus propios pasos en otro archivo de esta carpeta.

Las palabras clave en español (Dado / Cuando / Entonces / Y) corresponden a
@given / @when / @then de behave.
"""
from behave import given, then, when


def stock_de(context, sku):
    respuesta = context.cliente.get(f"/api/productos/{sku}")
    assert respuesta.status_code == 200, respuesta.get_data(as_text=True)
    return respuesta.json["stock"]


@given('que inicié sesión como "{usuario}" con la clave "{clave}"')
def iniciar_sesion(context, usuario, clave):
    context.respuesta = context.cliente.post("/api/sesion", json={"usuario": usuario, "clave": clave})
    assert context.respuesta.status_code == 200, context.respuesta.get_data(as_text=True)


@given('que el producto "{sku}" tiene stock {stock:d}')
def fijar_stock(context, sku, stock):
    admin = context.app.test_client()
    admin.post("/api/sesion", json={"usuario": "admin", "clave": "Admin#2024"})
    respuesta = admin.post(f"/api/productos/{sku}/movimientos", json={"tipo": "AJUSTE", "cantidad": stock})
    assert respuesta.status_code == 200, respuesta.get_data(as_text=True)


@when('registro una {tipo} de {cantidad:d} unidades del producto "{sku}"')
def registrar_movimiento(context, tipo, cantidad, sku):
    context.respuesta = context.cliente.post(f"/api/productos/{sku}/movimientos",
                                             json={"tipo": tipo.upper(), "cantidad": cantidad})


@then("la respuesta tiene el código {codigo:d}")
def verificar_codigo(context, codigo):
    obtenido = context.respuesta.status_code
    assert obtenido == codigo, f"se esperaba {codigo} y se obtuvo {obtenido}: {context.respuesta.get_data(as_text=True)}"


@then('el stock del producto "{sku}" es {stock:d}')
def verificar_stock(context, sku, stock):
    obtenido = stock_de(context, sku)
    assert obtenido == stock, f"se esperaba stock {stock} y se obtuvo {obtenido}"
