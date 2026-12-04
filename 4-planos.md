# Misión 4. Los planos

## Diagrama de casos de uso

Actores: **Cliente** (manda el pedido y confirma), **Operador de impresión** (recibe la cola), **Encargado** (cambia precios y recibe el reporte), **Reloj** (el disparador cada 5 min y a las 8:00) y **Gmail** (sistema externo donde llegan y salen los correos).

```mermaid
flowchart LR
    Cliente((Cliente))
    Operador((Operador de<br/>impresión))
    Encargado((Encargado))
    Reloj((Reloj<br/>disparador))
    Gmail[[Gmail]]

    subgraph Sistema["Sistema de cotización automática"]
        CU1([CU1 Recibir pedido por correo])
        CU2([CU2 Contar páginas del PDF])
        CU3([CU3 Asignar páginas a color y B/N])
        CU4([CU4 Validar pedido y avisar errores])
        CU5([CU5 Calcular cotización])
        CU6([CU6 Enviar cotización])
        CU7([CU7 Confirmar o cancelar pedido])
        CU8([CU8 Pasar a la cola de impresión])
        CU9([CU9 Enviar reporte diario])
        CU10([CU10 Actualizar precios y acabados])
    end

    Cliente --> CU1
    Cliente --> CU7
    Reloj --> CU1
    Reloj --> CU9
    CU1 -. include .-> CU2
    CU1 -. include .-> CU3
    CU1 -. include .-> CU4
    CU1 -. include .-> CU5
    CU5 -. include .-> CU6
    CU7 -. include .-> CU8
    CU1 --- Gmail
    CU6 --- Gmail
    CU8 --> Operador
    CU9 --> Encargado
    Encargado --> CU10
```

## Diagrama de clases

Clases del análisis. En Python se implementan como funciones y diccionarios (y la clase `Mensaje` en `correo.py`); la tabla de trazabilidad indica en qué archivo vive cada una.

```mermaid
classDiagram
    class CorreoPedido {
        +String idMensaje
        +String remitente
        +String cuerpo
        +Date fecha
        +adjuntosPdf() ArchivoPdf[]
        +textoNuevo() String
    }
    class ArchivoPdf {
        +String nombre
        +Byte[] bytes
        +contarPaginas() int
    }
    class Instrucciones {
        +String color
        +String bn
        +String acabado
        +String copias
        +String nombre
        +leer(cuerpo) Instrucciones
    }
    class RangoPaginas {
        +String texto
        +int[] paginas
        +bool resto
        +String[] errores
        +parsear(texto, total) RangoPaginas
        +compactar(paginas) String
    }
    class AsignacionPaginas {
        +int[] color
        +int[] bn
        +int[] sinIndicar
        +String[] errores
        +asignar(instrucciones, total) AsignacionPaginas
    }
    class ListaPrecios {
        +float color
        +float bn
        +Acabado[] acabados
        +leer() ListaPrecios
        +buscarAcabado(texto) Acabado
    }
    class Acabado {
        +String nombre
        +float precio
    }
    class Cotizacion {
        +LineaCotizacion[] lineas
        +float total
        +calcular(asignacion, acabado, copias, precios) Cotizacion
        +generarPdf() Blob
    }
    class LineaCotizacion {
        +String concepto
        +int cantidad
        +float unitario
        +float importe
    }
    class Pedido {
        +String folio
        +String cliente
        +String correo
        +int paginas
        +int copias
        +float total
        +String estado
        +Date vence
        +guardar()
        +cambiarEstado(estado)
    }
    class ColaImpresion {
        +int turno
        +String estado
        +agregar(pedido) int
    }
    class Bitacora {
        +String idMensaje
        +String tipo
        +String resultado
        +registrar(mensaje, tipo, resultado)
        +idsProcesados() Set
    }
    class ReporteDiario {
        +Date desde
        +enviar()
    }

    CorreoPedido "1" --> "0..1" ArchivoPdf : adjunta
    CorreoPedido "1" --> "1" Instrucciones : contiene
    Instrucciones "1" --> "2" RangoPaginas : color y B/N
    AsignacionPaginas ..> RangoPaginas : usa
    ListaPrecios "1" o-- "*" Acabado
    Cotizacion "1" *-- "1..3" LineaCotizacion
    Cotizacion ..> AsignacionPaginas : usa
    Cotizacion ..> ListaPrecios : usa
    Pedido "1" --> "1" Cotizacion : tiene
    Pedido "1" --> "1" ArchivoPdf : guarda
    ColaImpresion "1" o-- "*" Pedido : confirmados
    Bitacora "1" --> "*" CorreoPedido : registra
    ReporteDiario ..> Bitacora : lee
    ReporteDiario ..> ColaImpresion : lee
```

## Tabla de trazabilidad

Ningún requisito sin caso de uso y ninguna clase sin requisito. Los pasos son los del diagrama de [6-flujo.md](6-flujo.md).

| Requisito | Caso de uso | Clase | Paso del flujo | Dónde en el código |
|---|---|---|---|---|
| RF1 | CU1 Recibir pedido por correo | CorreoPedido, Bitacora | 1. Disparador cada 5 min · 2. Buscar correos nuevos | `main.py` → `revisar_correo`, `atender_mensaje` · `correo.py` → `Gmail.mensajes_recientes` · `datos.py` → `ids_procesados` |
| RF2 | CU2 Contar páginas del PDF | ArchivoPdf | 4. Contar páginas | `pdf_utils.py` → `contar_paginas` |
| RF3 | CU3 Asignar páginas a color y B/N | Instrucciones, RangoPaginas, AsignacionPaginas | 5. Leer rangos · 6. Asignar páginas | `rangos.py` → `leer_instrucciones`, `parsear_rangos`, `asignar_paginas` |
| RF4 | CU4 Validar pedido y avisar errores | AsignacionPaginas, Acabado | 7. ¿Hay errores? → responder error | `main.py` → `atender_pedido_nuevo` · `textos.py` → `cuerpo_error` |
| RF5 | CU5 Calcular cotización | Cotizacion, LineaCotizacion, ListaPrecios, Acabado | 8. Calcular total | `cotizacion.py` → `calcular_cotizacion`, `buscar_acabado`, `leer_copias` |
| RF6 | CU6 Enviar cotización | Cotizacion, Pedido | 9. Generar PDF · 10. Guardar pedido · 11. Responder al cliente | `pdf_utils.py` → `generar_pdf_cotizacion` · `correo.py` → `Gmail.enviar` · `datos.py` → `agregar` |
| RF7 | CU7 Confirmar o cancelar · CU8 Pasar a la cola | Pedido, ColaImpresion | 12. ¿Responde a una cotización? · 13. Confirmar · 14. Cola y aviso al operador | `main.py` → `atender_respuesta` · `datos.py` → `agregar_a_cola` · `textos.py` → `interpretar_respuesta` |
| RF8 | CU9 Enviar reporte diario | ReporteDiario, Bitacora, ColaImpresion | Disparador 8:00 → reporte | `main.py` → `reporte_diario` |
| RNF1 | CU1, CU9 (disparados por el Reloj) | — | 1. Disparadores en la nube | `.github/workflows/flujo.yml` (`schedule`) |
| RNF2 | CU4 | Bitacora | Cada correo se atiende por separado (try/except) | `main.py` → `revisar_correo` |
| RNF3 | CU10 Actualizar precios y acabados | ListaPrecios, Acabado | 8. Precios leídos de `datos/precios.csv` | `datos.py` → `leer_precios`, `leer_config` |
