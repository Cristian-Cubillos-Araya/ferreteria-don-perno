# Ferretería Don Perno: Sistema de Inventario y Pedidos v1.0

Aplicación web hecha en Python 3.12, Flask y SQLite que simula la primera versión de un sistema real.
Maneja productos, movimientos de stock, clientes, pedidos con estados, cupones, costo de envío, IVA y
reportes. Usted forma parte del equipo de QA y su trabajo es probarla con las técnicas vistas en clases.

> El equipo de desarrollo asegura que "todas las pruebas pasan". Eso no demuestra que la aplicación
> no tenga defectos.

## 1. Qué necesita

* [Docker Desktop](https://www.docker.com/products/docker-desktop/) abierto y funcionando (en Windows,
  con WSL 2), o Docker Engine con el plugin `docker compose`.
* Git. Si no lo tiene, descargue el repositorio como ZIP desde GitHub (botón **Code**, opción
  **Download ZIP**).
* Un editor de texto. Se recomienda VS Code. **No** necesita instalar Python.

## 2. Preparación del ambiente

```bash
git clone https://github.com/Cristian-Cubillos-Araya/ferreteria-don-perno.git ferreteria
cd ferreteria
```

Abra el archivo **`codigo.txt`** que está en la carpeta del proyecto, escriba su **código personal** y
guarde. Debe quedar así:

```
CODIGO=DP-XXXX-XXXX
```

Su código genera **su propia versión** de la aplicación en la carpeta `app/`. No lo comparta y no suba
`codigo.txt` a un repositorio público. Después levante el sistema:

```bash
docker compose up --build app
```

Abra **http://localhost:8000**. La primera vez demora unos minutos, porque descarga e instala las
dependencias. Para detenerlo use `Ctrl+C` o `docker compose down`. Cada vez que se levanta, la base de
datos vuelve a los datos de ejemplo.

> **Recomendación:** ejecute `docker compose build` antes del día de la prueba para dejar todo descargado.

### Usuarios de ejemplo

| Usuario | Clave        | Rol        |
|---------|--------------|------------|
| admin   | Admin#2024   | ADMIN      |
| bodega  | Bodega#2024  | BODEGUERO  |
| ventas  | Ventas#2024  | VENDEDOR   |
| rmolina | Ventas#2024  | VENDEDOR (cuenta bloqueada) |

### Clientes de ejemplo

| RUT          | Nombre                      | Región  | Premium |
|--------------|-----------------------------|---------|:-------:|
| 76543210-3   | Constructora Los Andes SpA  | RM      | Sí |
| 15234567-4   | María José Rojas            | CENTRO  | No |
| 77890123-4   | Ferretería El Faro Ltda.    | NORTE   | Sí |
| 9876543-3    | Pedro Aguilar Soto          | SUR     | No |
| 79112233-3   | Hostal Fin del Mundo        | AUSTRAL | Sí |
| 18456789-K   | Carolina Muñoz Vera         | AUSTRAL | No |
| 12345678-5   | Juan Pablo Díaz             | RM      | No |
| 96123456-5   | Inmobiliaria Elqui S.A.     | NORTE   | No |
| 10203040-0   | Rosa Elena Tapia            | CENTRO  | Sí |
| 16999888-4   | Andrés Fuentes              | RM      | Sí |

Cupones: `BIENVENIDA10`, `VERANO15`, `PERNO20`, `ULTIMODIA5` y `FUTURO8` (sus fechas aparecen en la
pantalla *Cupones*). Hay unos 225 productos; los SKU que van de `HER-0001` a `SEG-0003` tienen datos fijos.

## 3. Estructura del proyecto

```
app/                 su versión de la aplicación (se genera con su código y no se sube a git)
  logica/            reglas de negocio sin base de datos (ideales para pruebas de unidad)
  repositorio.py     consultas SQL
  servicios.py       casos de uso (reglas de negocio y base de datos)
  api.py, web.py     API JSON y páginas HTML
docs/requisitos.md   especificación (base de las pruebas de caja negra y de aceptación)
docs/api.md          endpoints de la API
tests/               pruebas con pytest (conftest.py trae fixtures listas para usar)
features/            pruebas de aceptación con behave (Gherkin en español)
locust/              pruebas de carga
entrega/INFORME.md   plantilla del informe que debe completar
```

## 4. Cómo ejecutar cada tipo de prueba

Todos los comandos se ejecutan **dentro de Docker** con el servicio `pruebas`
(`docker compose run --rm pruebas <comando>`). Los archivos se comparten con el contenedor, así que
puede editarlos en su computador y volver a ejecutar.

| Prueba | Comando |
|--------|---------|
| Todas las pruebas | `docker compose run --rm pruebas pytest -v` |
| Un archivo | `docker compose run --rm pruebas pytest tests/test_caja_negra.py -v` |
| Cobertura de sentencias y ramas | `docker compose run --rm pruebas pytest --cov=app --cov-branch --cov-report=term-missing` |
| Cobertura de un módulo | `docker compose run --rm pruebas pytest --cov=app.logica.precios --cov-branch --cov-report=term-missing` |
| Reporte HTML de cobertura | `docker compose run --rm pruebas pytest --cov=app --cov-branch --cov-report=html` (abra `htmlcov/index.html`) |
| Complejidad ciclomática | `docker compose run --rm pruebas radon cc -s app/logica` |
| Análisis estático | `docker compose run --rm pruebas ruff check app` |
| Mutación | `docker compose run --rm pruebas mutmut run`, luego `mutmut results` y `mutmut show <nombre>` |
| Aceptación (BDD) | `docker compose run --rm pruebas behave` |
| Carga con interfaz | `docker compose --profile carga up locust` y abra http://localhost:8089 (host: `http://app:8000`) |
| Carga sin interfaz | `docker compose run --rm pruebas locust -f locust/locustfile.py --host http://app:8000 --headless -u 20 -r 5 -t 60s --csv reportes/carga` |

Notas:

* **pytest:** use las fixtures de `tests/conftest.py` (`cliente_admin`, `cliente_ventas`, etc.). Cada
  prueba recibe una base de datos nueva. Las funciones de `app/logica/` se pueden importar y probar
  directamente, por ejemplo: `from app.logica.precios import descuento_por_volumen`.
* **mutmut:** el módulo que se muta se indica en `pyproject.toml` (`source_paths`) y las pruebas que se
  usan, en `pytest_add_cli_args_test_selection`. Borre la carpeta `mutants/` antes de cada ejecución.
* **behave:** los archivos `.feature` parten con `# language: es` y usan *Característica*, *Escenario*,
  *Esquema del escenario*, *Ejemplos*, *Dado*, *Cuando*, *Entonces* e *Y*. En los pasos escritos en
  Python se usan los decoradores `@given`, `@when` y `@then`.
* **Locust:** la aplicación tiene que estar levantada (`docker compose up app`) en otra terminal.
* **Hypothesis** también viene instalado, para pruebas basadas en propiedades. Úselo con las funciones de
  `app/logica/` y no con las fixtures `cliente_*`, que crean una base de datos por prueba.

## 5. Problemas frecuentes

| Problema | Solución |
|----------|----------|
| Aparece "Falta su CODIGO" o "no hay un código válido" | Abra `codigo.txt`, escriba `CODIGO=DP-XXXX-XXXX` y **guarde** el archivo. |
| Aparece "El código DP-... no es válido" | Revise letra por letra que sea igual al que le entregaron. |
| `Cannot connect to the Docker daemon` o `error during connect` | Abra Docker Desktop y espere a que diga *Engine running*. |
| Una cuenta quedó bloqueada en la aplicación (por ejemplo, `admin`) | Reinicie la aplicación con `docker compose restart app`; la base de datos vuelve a los datos de ejemplo. |
| Modificó `app/` y quiere la versión original | Borre la carpeta `app/` y ejecute cualquier comando de Docker. |
| El puerto 8000 está ocupado | En PowerShell: `$env:PUERTO=8080; docker compose up app` y abra http://localhost:8080 (en bash: `PUERTO=8080 docker compose up app`). |
| El puerto 8089 de Locust está ocupado | Use Locust sin interfaz (comando de la tabla anterior). |
| `mutmut` muestra resultados antiguos | Borre la carpeta `mutants/` y ejecute de nuevo. |
