# Especificación de requisitos: Sistema de Inventario y Pedidos v1.0

**Cliente:** Ferretería Don Perno. **Versión del documento:** 1.0.

Este documento es la **especificación** del sistema. Las pruebas de caja negra y de aceptación se diseñan
a partir de él y **no** a partir del código. Si el sistema hace algo distinto de lo que dice este
documento, el sistema tiene un defecto.

---

## Requisitos funcionales

### RF-01 Inicio de sesión y bloqueo de cuentas
1. El usuario ingresa con su nombre de usuario y su clave.
2. Si los datos son incorrectos, se muestra "Credenciales inválidas" y se cuenta un **intento fallido**.
3. Al acumular **3 intentos fallidos seguidos**, la cuenta queda **bloqueada**: se muestra "Cuenta
   bloqueada. Contacte al administrador" y desde ese momento no se puede ingresar, ni siquiera con la
   clave correcta.
4. Un ingreso correcto **deja en cero** el contador de intentos fallidos.
5. Solo un administrador puede desbloquear una cuenta.
6. En la API, las credenciales inválidas responden `401` y una cuenta bloqueada responde `423`.

### RF-02 Roles y permisos
Existen tres roles. Una acción no permitida responde `403`.

| Acción                          | ADMIN | BODEGUERO | VENDEDOR |
|---------------------------------|:-----:|:---------:|:--------:|
| Ver productos                   | Sí | Sí | Sí |
| Crear y editar productos        | Sí | Sí | No |
| Eliminar productos              | Sí | No | No |
| Registrar movimientos de stock  | Sí | Sí | No |
| Ver clientes                    | Sí | No | Sí |
| Ver pedidos                     | Sí | Sí | Sí |
| Crear pedidos y editar líneas   | Sí | No | Sí |
| Ver reportes                    | Sí | Sí | No |
| Crear cupones                   | Sí | No | No |
| Gestionar usuarios              | Sí | No | No |

Eventos de pedido que puede aplicar cada rol:

| Evento     | ADMIN | BODEGUERO | VENDEDOR |
|------------|:-----:|:---------:|:--------:|
| confirmar  | Sí | No | Sí |
| pagar      | Sí | No | Sí |
| despachar  | Sí | Sí | No |
| entregar   | Sí | Sí | No |
| cancelar   | Sí | No | Sí |
| devolver   | Sí | No | Sí |

### RF-03 Productos
| Campo     | Regla |
|-----------|-------|
| SKU       | 3 letras **mayúsculas**, un guion y 4 dígitos (por ejemplo, `MAR-0042`). No se puede repetir. Se ignoran los espacios al inicio y al final. |
| Nombre    | Entre 3 y 80 caracteres. |
| Precio    | Número entero en pesos, neto, entre 1 y 9.999.999. |
| Stock     | Número entero entre 0 y 9.999 (stock inicial; si no se indica, es 0). |
| Mínimo    | Número entero entre 1 y 999 (stock mínimo deseado). |

Al eliminar un producto, este queda inactivo y deja de aparecer en los listados y en las búsquedas.

### RF-04 Búsqueda de productos
Se buscan los productos **activos** cuyo nombre o SKU **contenga** el texto ingresado, sin distinguir
mayúsculas de minúsculas. Cualquier texto es una búsqueda válida, aunque no tenga resultados. El listado
se puede ordenar por `sku`, `nombre`, `precio` o `stock`; con cualquier otro valor se ordena por `sku`.

### RF-05 Movimientos de stock
| Tipo     | Efecto                       | Cantidad permitida  | Restricción |
|----------|------------------------------|---------------------|-------------|
| ENTRADA  | Suma la cantidad             | Entero, desde 1     | Si el stock resultante supera **9.999**, responde `409` |
| SALIDA   | Resta la cantidad            | Entero, desde 1     | Si el stock quedaría negativo, responde `409` |
| AJUSTE   | Deja el stock en la cantidad | Entero, de 0 a 9.999 | Se usa después de un inventario físico |

Una cantidad fuera de rango o un tipo desconocido se rechaza con `400`.

### RF-06 Estado del stock
Cada producto muestra un estado según su stock y su mínimo:

| Estado   | Condición                     |
|----------|-------------------------------|
| AGOTADO  | stock = 0                     |
| CRITICO  | 0 < stock ≤ mínimo            |
| BAJO     | mínimo < stock ≤ 2 × mínimo   |
| NORMAL   | stock > 2 × mínimo            |

### RF-07 Productos a reponer
El reporte "Productos a reponer" muestra **todos** los productos activos con **stock ≤ mínimo**, del más
urgente al menos urgente según (stock - mínimo). Si hay empate, se ordenan por SKU.

### RF-08 Clientes
Cada cliente tiene un RUT chileno válido: un número entre 1.000.000 y 99.999.999 y un dígito verificador
calculado con módulo 11. El RUT se puede escribir con o sin puntos, pero siempre con guion, y el dígito
verificador puede ser un número del `0` al `9`, `K` o `k`. Cada cliente pertenece a una región (`RM`,
`CENTRO`, `NORTE`, `SUR` o `AUSTRAL`) y puede ser **premium**.

### RF-09 Pedidos y sus estados
```
BORRADOR --confirmar--> CONFIRMADO --pagar--> PAGADO --despachar--> DESPACHADO --entregar--> ENTREGADO --devolver--> DEVUELTO
    |                       |                    |
    +-------cancelar--------+------cancelar------+------------------> CANCELADO
```
1. Solo se pueden agregar o quitar líneas mientras el pedido está en BORRADOR. Cada producto admite
   entre 1 y 1.000 unidades por pedido.
2. No se puede confirmar un pedido sin líneas.
3. Al **pagar**, el sistema verifica que haya stock para **todas** las líneas y descuenta el stock de
   **cada** producto según la cantidad de su línea. Si falta stock, el pedido no se paga y se responde `409`.
4. Al **cancelar** un pedido **PAGADO**, se repone el stock de cada línea. Cancelar un pedido en
   BORRADOR o CONFIRMADO no mueve stock.
5. Un pedido DESPACHADO, ENTREGADO, CANCELADO o DEVUELTO **no** se puede cancelar.
6. Cualquier evento que no esté permitido en el estado actual responde `409` y no cambia nada.
7. Al registrar un evento se puede indicar su fecha (`fecha`, en formato AAAA-MM-DD); si no se indica,
   se usa la fecha de hoy.

### RF-10 Descuento por volumen
Cada línea de un pedido recibe un descuento según la cantidad de unidades:

| Unidades     | Descuento |
|--------------|-----------|
| 1 a 11       | 0%        |
| 12 a 49      | 5%        |
| 50 a 99      | 10%       |
| 100 a 1.000  | 15%       |

### RF-11 Cupones
1. Un cupón tiene un porcentaje (de 1 a 50), una fecha de inicio, una fecha de término (**ambas
   incluidas**) y una cantidad de usos restantes.
2. Está **vigente** en una fecha si esa fecha cae dentro del período y le queda **al menos un uso**.
3. Un pedido puede llevar un cupón. Si el cupón está vigente en la fecha del pedido, se descuenta su
   porcentaje sobre el subtotal; si no, el pedido se calcula sin descuento (no es un error). Al pagar el
   pedido se descuenta un uso del cupón.
4. Al crear un cupón se indica su fecha de inicio y su duración en meses (de 1 a 24). La fecha de
   término es **el mismo día, tantos meses después**. Si ese día no existe en el mes de término (por
   ejemplo, 31 de enero más 1 mes), se usa **el último día de ese mes**.

### RF-12 Costo de envío
Tarifas por región: RM $3.990, CENTRO $5.990, NORTE $7.990, SUR $7.990 y AUSTRAL $12.990.

* En las regiones distintas de AUSTRAL, el envío es **gratis** si el cliente es premium **o** si el
  subtotal (después del cupón) es **mayor o igual a $60.000**. En otro caso se cobra la tarifa.
* En la región AUSTRAL, el envío es gratis solo si el cliente es premium **y** el subtotal es de al menos
  $60.000. Si cumple **solo una** de las dos condiciones, paga el **50%** de la tarifa, y si no cumple
  ninguna, paga la tarifa completa.

### RF-13 Totales del pedido
1. Valor de una línea = precio × cantidad, menos el descuento por volumen. Subtotal = suma de las líneas.
2. Descuento del cupón = porcentaje del cupón aplicado al subtotal (si el cupón está vigente).
3. El envío se calcula sobre (subtotal - descuento del cupón), según RF-12.
4. Neto = subtotal - descuento del cupón + envío. IVA = 19% del neto. Total = neto + IVA.
5. Los montos se redondean al peso más cercano; los valores terminados en ,5 se redondean **hacia arriba**.

### RF-14 Devoluciones
Un pedido ENTREGADO se puede devolver hasta **10 días corridos** después de la fecha de entrega. El día
de la entrega cuenta como día 0, y el día 10 todavía se puede devolver. La devolución repone el stock.

### RF-15 Reportes
* **Rotación:** unidades vendidas por producto en los últimos N días (por defecto, 30), de mayor a menor.
* **Cobertura:** para un producto, el promedio de unidades vendidas por día en los últimos N días (por
  defecto, 14) y los días completos que alcanza el stock a ese ritmo. Si no hubo ventas, se informa
  "sin consumo" (en la API, `null`).

### RF-16 Usuarios y política de claves
Un administrador crea los usuarios (nombre de usuario de 3 a 20 caracteres, nombre y rol). La clave debe:
* tener entre **8 y 64** caracteres (ambos incluidos);
* incluir al menos una letra mayúscula, un dígito y un símbolo de `!@#$%&*-_+.?`;
* **no** tener espacios.

---

## Requisitos no funcionales

**RNF-01 Rendimiento.** Con 20 usuarios concurrentes, el percentil 95 del tiempo de respuesta de
cualquier endpoint de la API debe ser **menor a 800 ms** y no debe haber errores.

**RNF-02 Seguridad.** Ninguna entrada del usuario puede alterar las consultas a la base de datos
(inyección SQL). Toda acción respeta la matriz de permisos de RF-02, incluso cuando se llama
directamente a la API.

**RNF-03 Robustez.** Si faltan datos, vienen nulos o tienen un tipo incorrecto, la API responde `400`
con un mensaje que explica el error. **Nunca** debe responder `500`.

**RNF-04 Usabilidad.** Un vendedor nuevo debe poder crear un pedido completo (cliente, líneas y
confirmación) en menos de 3 minutos sin ayuda. Los mensajes de error deben indicar qué hay que corregir.
