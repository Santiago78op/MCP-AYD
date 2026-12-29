---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Chris Richardson — microservices.io (Transactional outbox · Idempotent consumer) · Hohpe y Woolf — Enterprise Integration Patterns, Idempotent Receiver. Ejemplo real: proyecto Tiquetera (Software Avanzado, USAC, diciembre de 2026), ADR-02, ADR-08, ADR-09, ADR-11, docs/eventos/catalogo-eventos.md y PublicadorOutbox.java'
fecha: 2026-12-28
alias: "outbox, transactional outbox, patrón outbox, bandeja de salida, bandeja de salida transaccional, application events"
---

# Transactional Outbox

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-12-28; las salidas son las reales. Es una simulación mínima en memoria: muestra el mecanismo, no es una implementación de producción.

> Guardar el mensaje en la **misma base y la misma transacción** que el cambio de negocio, y que un proceso aparte lo envíe después al broker.

**El problema.** Un servicio tiene que actualizar su base **y** avisar por Kafka o RabbitMQ. Son dos sistemas y no comparten transacción. Si publica antes del `COMMIT`, puede avisar de algo que se deshizo; si publica después, puede morir en medio y no avisar nunca. A esto se le llama **doble escritura** (*dual write*). La transacción distribuida (2PC) no siempre está disponible y acopla el servicio a los dos sistemas.

**La solución.** Una tabla `outbox` en la base del servicio. La fila del negocio y la fila del evento se escriben juntas: existen las dos o ninguna. Un **relevo** (*message relay*) lee las filas pendientes, las publica y las marca.

## Cómo funciona

```mermaid
sequenceDiagram
    participant S as Servicio
    participant B as Base de datos
    participant R as Relevo
    participant K as Broker
    participant C as Consumidor
    S->>B: BEGIN, orden + fila en outbox, COMMIT
    R->>B: lee filas pendientes
    R->>K: publica
    K-->>R: confirma
    R->>B: marca publicado_en
    K->>C: entrega (una o más veces)
    C->>C: descarta si ya vio el id
```

| Participante | Rol |
|---|---|
| **Emisor** | el servicio: escribe negocio y evento en una transacción |
| **Outbox** | la tabla de mensajes por enviar |
| **Relevo** | publica lo pendiente y lo marca |
| **Consumidor** | descarta repetidos (*Idempotent Receiver*) |

El relevo tiene dos variantes, según Richardson:

| Variante | Cómo | A cambio |
|---|---|---|
| **Polling publisher** | consulta la tabla cada cierto tiempo | simple, pero agrega demora y consultas |
| **Transaction log tailing** | lee el registro de transacciones de la base | sin consultas, pero depende de cada motor de base de datos |

## Implementación

```typescript
type Evento = { id: number; tipo: string; ordenId: string; publicado: boolean }
let ordenes: string[] = [], outbox: Evento[] = []            // dos tablas de la MISMA base
const broker: Evento[] = []                                  // otro sistema: no comparte transacción

function transaccion(trabajo: () => void) {                  // todo o nada, como BEGIN / COMMIT
  const copia = { ordenes: [...ordenes], outbox: [...outbox] }
  try { trabajo() } catch (e) { ordenes = copia.ordenes; outbox = copia.outbox; console.log('  ROLLBACK:', (e as Error).message) }
}
function crearOrden(ordenId: string, falla = false) {
  transaccion(() => {
    ordenes.push(ordenId)
    outbox.push({ id: outbox.length + 1, tipo: 'OrdenCreada', ordenId, publicado: false })
    if (falla) throw new Error('se cayó antes del COMMIT')
  })
}
function relevo(morirAntesDeMarcar = false) {                // proceso aparte: lee, publica y marca
  for (const ev of outbox.filter(e => !e.publicado)) {
    broker.push({ ...ev })
    if (morirAntesDeMarcar) { console.log('  el relevo muere después de publicar', ev.ordenId); return }
    ev.publicado = true
  }
}
const vistos = new Set<number>(); let cobros = 0
function consumir() {                                        // consumidor idempotente: recuerda los ids
  for (const ev of broker.splice(0)) {
    if (vistos.has(ev.id)) { console.log('  duplicado ignorado: evento', ev.id); continue }
    vistos.add(ev.id); cobros++; console.log('  cobrada la orden', ev.ordenId)
  }
}
const estado = (n: string) => console.log(`${n}: órdenes=${ordenes.length} pendientes=${outbox.filter(e => !e.publicado).length} cobros=${cobros}`)
crearOrden('A'); estado('orden A guardada')
crearOrden('B', true); estado('orden B falló')
relevo(true); consumir(); estado('tras el primer relevo')
relevo(); consumir(); estado('tras reiniciar el relevo')
```

Salida:

```text
orden A guardada: órdenes=1 pendientes=1 cobros=0
  ROLLBACK: se cayó antes del COMMIT
orden B falló: órdenes=1 pendientes=1 cobros=0
  el relevo muere después de publicar A
  cobrada la orden A
tras el primer relevo: órdenes=1 pendientes=1 cobros=1
  duplicado ignorado: evento 1
tras reiniciar el relevo: órdenes=1 pendientes=0 cobros=1
```

Mirar dos momentos. La orden B falló y **tampoco** quedó su evento. El relevo murió después de publicar A y la publicó otra vez al volver: el consumidor la descartó y hay **un solo cobro**.

> [!warning] La trampa: el outbox no da "exactamente una vez"
> Garantiza que el evento sale **al menos una vez**. Puede salir repetido, así que el consumidor tiene que ser idempotente. El outbox resuelve el evento **perdido**, no el **duplicado**.

## Cuándo usarlo y cuándo no

| Usarlo | No usarlo |
|---|---|
| un cambio en la base tiene que avisarse sí o sí a otro servicio | nadie más necesita enterarse del cambio |
| el servicio participa en una [[Saga]] | perder un aviso no importa (métricas, por ejemplo) |
| el broker puede caerse y no se quieren perder eventos | el que lee es del mismo proceso y la misma base: alcanza la transacción |

## Consecuencias

| Ventajas | Costos |
|---|---|
| no hay eventos perdidos ni inventados, sin 2PC | una tabla, un proceso y una limpieza de filas viejas más |
| si el broker cae, los eventos esperan en la tabla | la entrega es diferida: el otro servicio se entera un poco después |
| se puede conservar el orden por agregado | con varios relevos en paralelo hay que cuidar ese orden |
|  | obliga a consumidores idempotentes |
|  | es fácil olvidarse de escribir la fila del evento |

Se vigila con dos números: filas pendientes y antigüedad de la más vieja.

## En la práctica: la Tiquetera

- Cada módulo productor tiene su `outbox`. Reservar un asiento guarda asiento, reserva y evento `ReservaCreada` en una sola transacción (ADR-02).
- El relevo es *polling*: corre cada 500 ms (catálogo de eventos) y toma filas con esta consulta, tomada de `PublicadorOutbox.java`. `SKIP LOCKED` permite varias réplicas sin que dos tomen la misma fila:

```sql
SELECT id, agregado_id, tipo, payload::text AS payload, correlacion_id
FROM ordenes.outbox               -- el esquema es un parámetro en el código
WHERE publicado_en IS NULL
ORDER BY ocurrido_en
LIMIT ?
FOR UPDATE SKIP LOCKED;
```

- Los consumidores guardan el `evento-id` en Redis; si Redis falla, protege el `orden_id` único de la base.
- Con dos de tres brokers caídos el productor recibe `NOT_ENOUGH_REPLICAS` y los eventos esperan en la tabla (ADR-09).
- Quien publica no es quien atendió la petición, y ahí se cortaba la traza. Se guarda el `traceparent` en una columna (ADR-11).

## Por qué es arquitectónico y con qué se relaciona

Atiende **un** aspecto (avisar sin perder mensajes), pero cambia cómo se comunica el servicio con todos sus consumidores.

| Se relaciona con | Cómo |
|---|---|
| [[Store and forward]] | es el mismo principio, guardar y reenviar; el outbox agrega que se guarda **en la transacción del negocio** |
| [[Saga]] | cada paso cambia su base y avisa: necesita el outbox |
| [[Event Sourcing]] | la alternativa: si los eventos **son** los datos, no hay doble escritura |
| [[CQRS]] | alimenta las vistas de lectura |
| [[Polling]] | la variante más simple del relevo |

---

## Notas relacionadas

- [[Patrones arquitectónicos III]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué es la doble escritura y por qué no se arregla publicando después del `COMMIT`?
2. ¿Por qué el outbox no elimina la necesidad de un consumidor idempotente?
3. ¿En qué se diferencian *polling publisher* y *transaction log tailing*?
4. ¿Qué le agrega el outbox a Store and forward?
