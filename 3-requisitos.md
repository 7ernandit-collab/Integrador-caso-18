# Misión 3. Requisitos

Los datos de prueba mencionados están en [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md).

## Requisitos funcionales

| ID | Requisito | Se cumple si... | Prioridad |
|---|---|---|---|
| RF1 | El sistema lee cada correo nuevo que llega a la cuenta de la imprenta, sin que nadie lo abra. | Con los 14 correos de prueba P1 a P14, los 14 quedan registrados en `datos/bitacora.csv` en menos de 20 minutos, y ninguno se registra dos veces. | Debe |
| RF2 | El sistema cuenta las páginas del PDF adjunto. | Con tesis-12p, volante-1p y reporte-30p el número de páginas de la cotización es 12, 1 y 30, igual que en el visor de PDF. | Debe |
| RF3 | **(Restricción del caso)** El sistema separa las páginas a color y en blanco y negro según los rangos que escribe el cliente (`Color: 1-3, 8`, `B/N: 4-7`, `todas`, `el resto`); si el cliente solo indica un tipo, las demás páginas van al otro; cada tipo se cobra con su precio. | En P1 cotiza 4 páginas a color y 8 en B/N; en P3 cotiza 4 a color y 26 en B/N; en P5 cotiza 2 a color y 10 en B/N. | Debe |
| RF4 | El sistema valida el pedido y, si tiene errores, responde al cliente qué debe corregir y no lo cotiza. | Cada correo P7 a P14 recibe una respuesta con el error correcto (página en los dos tipos, sin PDF, PDF dañado, página inexistente, acabado o copias inválidos, sin rangos, dos PDF) y ninguno aparece en `datos/pedidos.csv`. | Debe |
| RF5 | El sistema calcula el total: páginas a color × precio color + páginas B/N × precio B/N + acabado, todo por el número de copias, con los precios de `datos/precios.csv`. | Los totales de P1 a P6 son $108, $400, $135, $165, $18 y $152. Si se cambia el precio de color a $5, la siguiente cotización usa $5 sin tocar el código. | Debe |
| RF6 | El sistema envía la cotización en PDF al cliente, en el mismo hilo de su correo, con folio y vigencia. | El cliente de P1 recibe en menos de 20 minutos una respuesta con el PDF `Cotizacion-C18-XXXX.pdf`, el desglose y el total. | Debe |
| RF7 | Cuando el cliente responde CONFIRMO, el pedido pasa a la cola de impresión: se le asigna turno en `datos/cola.csv` y se avisa al operador con el PDF del cliente adjunto. Una cotización cancelada, vencida o ya confirmada no entra otra vez. | Con P15 aparece un renglón en `datos/cola.csv` con turno, rangos y acabado, el operador recibe el aviso con el PDF y el cliente su turno; con P16 no se crea otro renglón; con P17 el pedido queda CANCELADO. | Debe |
| RF8 | Cada mañana el responsable recibe un reporte con las cotizaciones, confirmaciones y errores del día anterior y la cola pendiente. | A las 8:00 llega un correo con los conteos que coinciden con `datos/bitacora.csv` y la lista de turnos pendientes. | Debería |

## Requisitos no funcionales

| ID | Requisito | Se cumple si... | Prioridad |
|---|---|---|---|
| RNF1 | Disponibilidad: el flujo corre en la nube, sin ninguna computadora del equipo encendida. | Con las computadoras apagadas se manda P1 desde un celular y la cotización llega en menos de 20 minutos. | Debe |
| RNF2 | Robustez: un correo con datos malos o un archivo dañado no detiene el proceso de los demás. | Al mandar juntos P9, P10 y P1, P1 se cotiza bien y P9 y P10 reciben su error. | Debe |
| RNF3 | Mantenibilidad y seguridad: precios, acabados y vigencia se cambian en `datos/*.csv`, no en el código; la cuenta de Gmail y su contraseña de aplicación viven en GitHub Secrets, nunca en el repositorio. | Se agrega el acabado «Laminado» en `datos/precios.csv` y el siguiente pedido con ese acabado se cotiza; buscar «contrasena» o «@gmail» en `flujo/` no encuentra ningún valor real. | Debe |
