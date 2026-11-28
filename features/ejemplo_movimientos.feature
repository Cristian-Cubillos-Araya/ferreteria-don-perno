# language: es
Característica: Registro de movimientos de inventario (ejemplo)
  Como bodeguero
  quiero registrar la mercadería que entra a la bodega
  para que el stock del sistema coincida con el stock físico

  Escenario: Una entrada aumenta el stock
    Dado que inicié sesión como "bodega" con la clave "Bodega#2024"
    Y que el producto "HER-0001" tiene stock 10
    Cuando registro una entrada de 5 unidades del producto "HER-0001"
    Entonces la respuesta tiene el código 200
    Y el stock del producto "HER-0001" es 15

  Escenario: Una salida mayor que el stock es rechazada
    Dado que inicié sesión como "bodega" con la clave "Bodega#2024"
    Y que el producto "HER-0001" tiene stock 10
    Cuando registro una salida de 11 unidades del producto "HER-0001"
    Entonces la respuesta tiene el código 409
    Y el stock del producto "HER-0001" es 10
