# API REST (JSON), con prefijo `/api`

La sesión se mantiene con una cookie: primero se llama a `POST /api/sesion` y después a los demás
endpoints. Con `requests` use un `requests.Session()`; en pytest use las fixtures de `tests/conftest.py`.

| Método | Ruta | Cuerpo o parámetros | Respuesta |
|---|---|---|---|
| GET    | `/api/salud` | Ninguno | `{"estado": "ok", "version": "1.0.0"}` |
| POST   | `/api/sesion` | `{"usuario", "clave"}` | `200` con los datos del usuario, `401` o `423` (cuenta bloqueada) |
| DELETE | `/api/sesion` | Ninguno | `204` |
| GET    | `/api/productos` | `?q=texto&orden=sku\|nombre\|precio\|stock` | Lista de productos con su `estado` |
| POST   | `/api/productos` | `{"sku","nombre","categoria","precio","stock","minimo"}` | `201` con el producto, o `400` con `{"error","errores":[...]}` |
| GET    | `/api/productos/<sku>` | Ninguno | El producto, o `404` |
| PUT    | `/api/productos/<sku>` | `{"nombre","categoria","precio","minimo"}` (todos opcionales) | El producto actualizado |
| DELETE | `/api/productos/<sku>` | Ninguno | `204` |
| POST   | `/api/productos/<sku>/movimientos` | `{"tipo": "ENTRADA\|SALIDA\|AJUSTE", "cantidad", "motivo"}` | `{"sku","stock"}`, `400` o `409` |
| GET    | `/api/clientes` | Ninguno | Lista de clientes |
| GET    | `/api/cupones` | Ninguno | Lista de cupones |
| POST   | `/api/cupones` | `{"codigo","porcentaje","desde":"AAAA-MM-DD","meses","usos"}` | `201` con el cupón |
| GET    | `/api/pedidos` | `?estado=...` | Lista de pedidos |
| POST   | `/api/pedidos` | `{"cliente_rut", "cupon" (opcional), "fecha" (opcional)}` | `201` con el detalle del pedido |
| GET    | `/api/pedidos/<id>` | Ninguno | Detalle con las líneas, `totales` y `eventos_disponibles` |
| POST   | `/api/pedidos/<id>/lineas` | `{"sku","cantidad"}` | `201` con el detalle |
| DELETE | `/api/pedidos/<id>/lineas/<linea_id>` | Ninguno | El detalle actualizado |
| POST   | `/api/pedidos/<id>/eventos` | `{"evento", "fecha" (opcional)}` | El detalle, `403` o `409` |
| GET    | `/api/reportes/reponer` | Ninguno | Productos a reponer |
| GET    | `/api/reportes/rotacion` | `?dias=30` | Unidades vendidas por producto |
| GET    | `/api/reportes/cobertura/<sku>` | `?dias=14` | Promedio diario y días de cobertura |
| GET    | `/api/usuarios` | Ninguno | Lista de usuarios |
| POST   | `/api/usuarios` | `{"usuario","nombre","rol","clave"}` | `201` |
| POST   | `/api/usuarios/<id>/desbloquear` | Ninguno | `200` |

Ejemplo con `requests` contra la aplicación levantada:

```python
import requests
s = requests.Session()
s.post("http://app:8000/api/sesion", json={"usuario": "admin", "clave": "Admin#2024"})
print(s.get("http://app:8000/api/productos", params={"q": "martillo"}).json())
```

Dentro de los contenedores el servidor se llama `app`; desde su navegador se usa `localhost`.
