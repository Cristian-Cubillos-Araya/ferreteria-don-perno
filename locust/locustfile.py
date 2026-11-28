"""Prueba de carga con Locust (plantilla base).

Con interfaz web: docker compose --profile carga up locust   y abra http://localhost:8089
Sin interfaz:   docker compose run --rm pruebas locust -f locust/locustfile.py --host http://app:8000 \
                    --headless -u 20 -r 5 -t 60s --csv reportes/carga

La aplicación debe estar levantada con `docker compose up app`.
"""
from locust import HttpUser, between, task


class Vendedor(HttpUser):
    wait_time = between(1, 2)

    def on_start(self):
        self.client.post("/api/sesion", json={"usuario": "ventas", "clave": "Ventas#2024"})

    @task(3)
    def listar_productos(self):
        self.client.get("/api/productos")

    @task(1)
    def ver_pedido(self):
        self.client.get("/api/pedidos/1", name="/api/pedidos/[id]")

    # Agregue aquí los tipos de usuario y las tareas que necesite su prueba.
