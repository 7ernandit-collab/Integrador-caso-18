# Misión 6. Prueba de funcionamiento

## Diagrama del flujo

```mermaid
flowchart TD
    D1[/"1. Disparador: GitHub Actions cada 5 minutos"/] --> RA["1b. Reintentar avisos al operador pendientes (cola.aviso = REINTENTAR)"]
    RA --> P2["2. Leer por IMAP los correos de los últimos 7 días cuya huella no esté en datos/bitacora.csv"]
    P2 --> Q0{"¿Correo automático o anterior a procesar_desde?"}
    Q0 -- Sí --> IGN["Registrar IGNORADO (solo huella del id, sin remitente)"]
    Q0 -- No --> QP{"2b. ¿Remitente en REMITENTES_PRUEBA?"}
    QP -- No --> IGN
    QP -- Sí --> Q1{"12. ¿Responde a una cotización (folio en el asunto o In-Reply-To) y no trae PDF?"}

    Q1 -- No: pedido nuevo --> P3{"3. ¿Trae exactamente un PDF?"}
    P3 -- No --> ERR
    P3 -- Sí --> P4["4. Contar páginas del PDF (pypdf)"]
    P4 --> P5["5. Leer del cuerpo: Color, Blanco y negro, Acabado, Copias, Nombre"]
    P5 --> P6["6. Asignar cada página a color o B/N (restricción: rangos, «todas», «el resto»)"]
    P6 --> Q7{"7. ¿Hay errores? PDF dañado, página inexistente, página en los dos tipos, acabado o copias inválidos, sin rangos"}
    Q7 -- Sí --> ERR["Responder al cliente qué corregir y registrar ERROR"]
    Q7 -- No --> P8["8. Calcular total con datos/precios.csv color × $ + B/N × $ + acabado, por copias"]
    P8 --> P9["9. Generar cotización en PDF (fpdf2)"]
    P9 --> P10["10. Guardar PDF del cliente en archivos/pedidos/ y renglón en datos/pedidos.csv (COTIZADO, vence en 7 días)"]
    P10 --> P11["11. Responder por SMTP con desglose + PDF y registrar COTIZADO"]

    Q1 -- Sí --> QR{"12b. ¿Lo manda el mismo correo que pidió la cotización?"}
    QR -- No --> RECH["Registrar RECHAZADO; el pedido no cambia"]
    QR -- Sí --> Q13{"13. ¿Qué dice el cliente?"}
    Q13 -- CANCELAR --> CAN["Estado CANCELADO y avisar"]
    Q13 -- Otra cosa --> REC["Recordar cómo confirmar"]
    Q13 -- CONFIRMO --> Q14{"¿Sigue COTIZADO y vigente?"}
    Q14 -- "Ya confirmado / vencido" --> AV["Avisar al cliente; no se duplica"]
    Q14 -- Sí --> P14["14. Estado CONFIRMADO y renglón en datos/cola.csv con turno"]
    P14 --> P15["15. Aviso al operador con el PDF adjunto, rangos de color/B/N, acabado y copias + turno al cliente (si falla: aviso = REINTENTAR)"]

    P11 & ERR & CAN & REC & AV & P15 & IGN & RECH --> G["16. Commit de datos/ y archivos/ al repositorio"]

    D2[/"Disparador diario 8:00 (14:00 UTC)"/] --> R["Reporte al encargado: cotizados, confirmados, errores, cola pendiente"]
