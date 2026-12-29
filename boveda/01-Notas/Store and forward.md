---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software*, capítulo de patrones arquitectónicos (DTO · DAO · Polling · Webhook · Store and forward) Contraste: Martin Fowler — *Patterns of Enterprise Application Architecture*, Data Transfer Object · Hohpe y Woolf — *Enterprise Integration Patterns*, Guaranteed Delivery · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/17-patrones-arquitectonicos-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Store and forward

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. Polling y Webhook corren sobre servidores HTTP de verdad.


> Implementa el almacenamiento local de los mensajes antes de su envío, garantizando que no se pierdan durante la transmisión en un sistema distribuido.

*Fuente de la definición: Blancarte. En *Enterprise Integration Patterns* es el mecanismo de **Guaranteed Delivery**.*

**El problema.** Tres riesgos al comunicar dos componentes: falla la red, el receptor está caído, o el más peligroso según Blancarte, **el emisor cree que el receptor recibió el mensaje pero este no pudo procesarlo**: se confirmó el pedido y el paquete nunca salió.

**La solución.** El mensaje se **guarda antes** de intentar enviarlo, y se borra **solo después** de la confirmación. En palabras de *Enterprise Integration Patterns*: el mensaje no se elimina de un almacén hasta que fue reenviado y guardado con éxito en el siguiente. En sistemas reales lo hace un **middleware orientado a mensajes** (una cola), y el envío pasa a ser asíncrono.

## Cómo funciona

```mermaid
sequenceDiagram
    participant E as Emisor
    participant B as Buzón en disco
    participant R as Receptor
    E->>B: 1. guardar mensaje
    B->>R: 2. reenviar
    R--xB: sin respuesta
    Note over B: el mensaje sigue guardado
    B->>R: 3. reintentar
    R-->>B: confirmación
    B->>B: 4. borrar mensaje
```

| Participante | Rol |
|---|---|
| **Productor** | genera el mensaje y sigue con lo suyo |
| **Almacén** | persiste el mensaje hasta la confirmación |
| **Consumidor** | procesa y confirma |

## Implementación

```typescript
import { mkdtempSync, readFileSync, writeFileSync, existsSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
interface Mensaje { id: string; cuerpo: string }
class Buzon {                                          // la "bandeja de salida", persistida en disco
  private ruta: string
  constructor(ruta: string) { this.ruta = ruta }
  pendientes(): Mensaje[] { return existsSync(this.ruta) ? JSON.parse(readFileSync(this.ruta, 'utf8')) : [] }
  guardar(m: Mensaje) { writeFileSync(this.ruta, JSON.stringify([...this.pendientes(), m])) }      // 1. STORE
  borrar(id: string) { writeFileSync(this.ruta, JSON.stringify(this.pendientes().filter(m => m.id !== id))) }
}
class Receptor {
  disponible = false; procesados: string[] = []; private vistos = new Set<string>(); perderConfirmacion = false
  recibir(m: Mensaje): boolean {
    if (!this.disponible) throw new Error('receptor caído')
    if (!this.vistos.has(m.id)) { this.vistos.add(m.id); this.procesados.push(m.cuerpo) }           // idempotente
    if (this.perderConfirmacion) { this.perderConfirmacion = false; throw new Error('se perdió la confirmación') }
    return true
  }
}
function reenviar(buzon: Buzon, receptor: Receptor): string {                                        // 2. FORWARD
  const log: string[] = []
  for (const m of buzon.pendientes()) {
    try { receptor.recibir(m); buzon.borrar(m.id); log.push(`${m.id} entregado`) }                    // se borra recién con la confirmación
    catch (e) { log.push(`${m.id} falló (${(e as Error).message})`) }
  }
  return log.join('; ')
}
const ruta = join(mkdtempSync(join(tmpdir(), 'saf-')), 'salida.json')
const buzon = new Buzon(ruta); const receptor = new Receptor()
buzon.guardar({ id: 'm1', cuerpo: 'pedido 101' }); buzon.guardar({ id: 'm2', cuerpo: 'pedido 102' })
console.log('intento 1:', reenviar(buzon, receptor), '| en disco:', buzon.pendientes().length)
const trasReinicio = new Buzon(ruta)                    // el emisor se reinicia: los mensajes siguen ahí
receptor.disponible = true; receptor.perderConfirmacion = true
console.log('intento 2:', reenviar(trasReinicio, receptor), '| en disco:', trasReinicio.pendientes().length)
console.log('intento 3:', reenviar(trasReinicio, receptor), '| en disco:', trasReinicio.pendientes().length)
console.log('procesados por el receptor:', receptor.procesados)
```

Salida:

```text
intento 1: m1 falló (receptor caído); m2 falló (receptor caído) | en disco: 2
intento 2: m1 falló (se perdió la confirmación); m2 entregado | en disco: 1
intento 3: m1 entregado | en disco: 0
procesados por el receptor: [ 'pedido 101', 'pedido 102' ]
```

Tres intentos:

1. Receptor caído: los dos mensajes **siguen en disco**.
2. El emisor se "reinicia" (se crea un buzón nuevo sobre el mismo archivo) y los mensajes siguen ahí. `m2` se entrega. `m1` se procesa pero **la confirmación se pierde**, así que queda pendiente.
3. `m1` se envía otra vez. El receptor lo reconoce por su `id` y **no lo procesa dos veces**.

El resultado final tiene cada pedido una sola vez. Esa es la consecuencia inevitable del patrón: garantiza entrega **al menos una vez**, así que el receptor tiene que ser **idempotente**.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Perder un mensaje es inaceptable | pedidos, pagos, facturas |
| El receptor puede no estar disponible | mantenimiento, caídas, red inestable |
| Hay picos de carga | la cola hace de embudo: el consumidor procesa a su ritmo |
| Aplicaciones que funcionan sin conexión | se guarda local y se sincroniza después |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| entrega garantizada, aunque sea más tarde | **entrega repetida**: el receptor debe ser idempotente |
| desacopla productor y consumidor | el productor no recibe la respuesta de inmediato |
| absorbe picos | más lento: cada mensaje se escribe en disco |
|  | un componente más que operar, y espacio en disco |

## Por qué es arquitectónico y con qué se implementa

Cambia la comunicación de **síncrona a asíncrona**: el emisor ya no espera, y eso afecta a los dos lados y a cómo se manejan los errores. En AYD2 aparece como ejemplo de driver de fiabilidad: *"no perder transacciones ante caída de red (persistencia local + sincronización)"*.

| Se implementa con | Dónde |
|---|---|
| **Command** | el mensaje es una solicitud convertida en objeto, que se puede guardar y reintentar |
| **Memento** | el estado persistido que permite retomar |
| **Proxy** | el cliente de mensajería que oculta el almacenamiento |

El correo electrónico es el caso clásico: cada servidor guarda el mensaje antes de pasarlo al siguiente. Se combina con **Circuit Breaker** ([[Patrones arquitectónicos II]]): cuando el circuito está abierto, la respuesta alternativa suele ser encolar.

---

## Notas relacionadas

- [[Patrones arquitectónicos I]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase
- [[Transactional Outbox]] — guardar el mensaje en la misma transacción que el negocio

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Store and forward y cómo funciona?
2. ¿Por qué Store and forward es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Store and forward y qué costo trae?
