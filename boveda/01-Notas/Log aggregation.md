---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Log aggregation

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.


> Centraliza los registros de ejecución de múltiples servicios en una única fuente de datos, lo que permite consultarlos y analizarlos sin acceder a los servidores.

*Fuente de la definición: Blancarte. microservices.io: "un servicio de registro centralizado que agrega los registros de cada instancia".*

**El problema.** En una arquitectura distribuida cada servicio escribe sus registros en su propia máquina, y con varias instancias por servicio no se sabe cuál atendió qué. "Recuperar la traza de ejecución se convierte en un verdadero dolor de cabeza": una transacción puede obligar a revisar docenas de archivos.

**La solución.** Un componente **agregador** recolecta los registros de todos los servicios y los guarda en un almacén central con búsqueda. Y un **identificador de correlación** viaja con cada petición, para poder reunir todo lo que le pasó.

## Cómo funciona

```mermaid
flowchart LR
    P["pedidos"] --> A["Agregador"]
    G["pagos"] --> A
    E["envíos"] --> A
    A --> B[("Almacén central")]
    B --> U["Búsqueda y alertas"]
```

| Participante | Rol |
|---|---|
| **Servicios** | emiten registros con el identificador de correlación |
| **Agregador** | recolecta: por HTTP, por una cola o leyendo archivos |
| **Almacén y consulta** | búsqueda, análisis, alertas |

## Implementación

```typescript
import { randomUUID } from 'node:crypto'
interface Entrada { ts: number; servicio: string; instancia: string; nivel: 'INFO' | 'ERROR'; correlacion: string; mensaje: string }
class Agregador {                                      // almacén central
  private entradas: Entrada[] = []
  recibir(e: Entrada) { this.entradas.push(e) }
  buscar(filtro: Partial<Entrada>) { return this.entradas.filter(e => Object.entries(filtro).every(([k, v]) => e[k as keyof Entrada] === v)).sort((a, b) => a.ts - b.ts) }
  get total() { return this.entradas.length }
}
let reloj = 0
const agregador = new Agregador()
const registrador = (servicio: string, instancia: string) => (nivel: Entrada['nivel'], correlacion: string, mensaje: string) =>
  agregador.recibir({ ts: reloj++, servicio, instancia, nivel, correlacion, mensaje })
const logPedidos = registrador('pedidos', 'pedidos-2'), logPagos = registrador('pagos', 'pagos-5'), logEnvios = registrador('envios', 'envios-1')

function comprar(pedido: number, tarjetaValida: boolean) {
  const id = randomUUID().slice(0, 8)                  // un identificador por petición, que viaja entre servicios
  logPedidos('INFO', id, `pedido ${pedido} recibido`)
  if (!tarjetaValida) { logPagos('ERROR', id, `tarjeta rechazada para el pedido ${pedido}`); logPedidos('INFO', id, `pedido ${pedido} cancelado`); return id }
  logPagos('INFO', id, `cobro del pedido ${pedido} aprobado`); logEnvios('INFO', id, `envío del pedido ${pedido} programado`)
  return id
}
comprar(101, true); const fallido = comprar(102, false); comprar(103, true)
console.log('entradas en total:', agregador.total, 'de 3 servicios')
console.log('la traza de UNA petición, entre servicios:')
for (const e of agregador.buscar({ correlacion: fallido })) console.log(`  ${e.servicio.padEnd(8)} ${e.instancia.padEnd(10)} ${e.nivel.padEnd(5)} ${e.mensaje}`)
console.log('errores:', agregador.buscar({ nivel: 'ERROR' }).map(e => `${e.servicio}: ${e.mensaje}`))
```

Salida:

```text
entradas en total: 9 de 3 servicios
la traza de UNA petición, entre servicios:
  pedidos  pedidos-2  INFO  pedido 102 recibido
  pagos    pagos-5    ERROR tarjeta rechazada para el pedido 102
  pedidos  pedidos-2  INFO  pedido 102 cancelado
errores: [ 'pagos: tarjeta rechazada para el pedido 102' ]
```

Nueve entradas de tres servicios, entremezcladas. Filtrando por el identificador de **una** petición sale su traza completa en orden, a través de dos servicios: recibido, tarjeta rechazada, cancelado. Sin el identificador, esas tres líneas estarían perdidas entre las demás y en máquinas distintas.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Arquitecturas distribuidas y microservicios | la traza cruza varios procesos |
| Varias instancias por servicio | no se sabe cuál atendió |
| Se quiere que el equipo investigue sin entrar a los servidores | seguridad y autonomía |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| los errores se encuentran rápido | manejar mucho volumen exige **infraestructura considerable** |
| no hace falta acceso al sistema operativo | hay que cuidar que no se registren datos sensibles |
| trazabilidad de punta a punta | el identificador debe propagarse en **todas** las llamadas |
| permite alertas |  |

## Por qué es arquitectónico y con qué se implementa

Es transversal: **todos** los servicios tienen que emitir en el mismo formato y propagar el mismo identificador. No vive dentro de ninguno.

| Se implementa con | Dónde |
|---|---|
| **Observer** | los servicios publican y el agregador recibe |
| **Decorator / Proxy** | envolver cada llamada para registrar sin tocar la lógica ([[Patrones estructurales]]) |
| **Chain of Responsibility** | el filtro que asigna y propaga el identificador |

Patrones vecinos en microservices.io: **trazas distribuidas** (el identificador en cada mensaje) y **seguimiento de excepciones**. Para el usuario, ese identificador es lo que conviene mostrar en una pantalla de error: "algo salió mal, código de referencia A1B2", con lo que soporte encuentra la traza.

---

## Notas relacionadas

- [[Patrones arquitectónicos II]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Log aggregation y cómo funciona?
2. ¿Por qué Log aggregation es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Log aggregation y qué costo trae?
