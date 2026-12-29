---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Martin Fowler — Event Sourcing (2005) · Chris Richardson — microservices.io (Event sourcing). La relación con la Tiquetera (Software Avanzado, USAC, diciembre de 2026) es análisis propio sobre ADR-02 y ADR-03: ese proyecto no usa Event Sourcing'
fecha: 2026-12-28
alias: "event sourcing, abastecimiento de eventos, almacenamiento de eventos, event store, eventos como fuente de verdad"
---

# Event Sourcing

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-12-28; las salidas son las reales. Es una simulación mínima en memoria: muestra el mecanismo, no es una implementación de producción.

> Guardar **todos los cambios** de estado como una secuencia de eventos, y obtener el estado actual volviéndolos a aplicar.

**El problema.** Una tabla guarda cómo está algo, no cómo llegó ahí. Con `UPDATE asiento SET estado = 'VENDIDO'` se pierde quién lo reservó antes y por qué se liberó. Además, actualizar la tabla y publicar el evento son dos escrituras que pueden quedar a medias.

**La solución.** La fuente de verdad es la lista de eventos, a la que **solo se agrega**. El estado es un cálculo. Como guardar el cambio y guardar el evento son la misma escritura, la doble escritura desaparece.

## Cómo funciona

```mermaid
flowchart LR
    C["Comando<br/>reservar"] --> R["1. reconstruir<br/>el estado"]
    R --> D{"2. ¿la regla<br/>lo permite?"}
    D -->|no| X["rechazar"]
    D -->|sí| E[("3. agregar evento<br/>al event store")]
    E --> P["4. avisar a<br/>suscriptores"]
    P --> V[("vistas de lectura")]
    E -. eventos previos .-> R
```

| Participante | Rol |
|---|---|
| **Evento** | un hecho en pasado: `Reservado`, `Vendido`. No se edita ni se borra |
| **Event store** | guarda los eventos por entidad, en orden |
| **Función de aplicación** | estado + evento → estado nuevo |
| **Snapshot** | una foto del estado para no repetir toda la historia |

## Implementación

```typescript
type Evento =
  | { tipo: 'Reservado'; comprador: string }
  | { tipo: 'Liberado'; motivo: string }
  | { tipo: 'Vendido'; comprador: string }
type Asiento = { estado: string; comprador: string | null }
const inicial: Asiento = { estado: 'DISPONIBLE', comprador: null }
function aplicar(a: Asiento, e: Evento): Asiento {            // función pura: sin efectos externos
  switch (e.tipo) {
    case 'Reservado': return { estado: 'RESERVADO', comprador: e.comprador }
    case 'Liberado': return inicial
    case 'Vendido': return { estado: 'VENDIDO', comprador: e.comprador }
  }
}
const historial: Evento[] = []                                // solo se agrega, nunca se edita
const reconstruir = (hasta = historial.length) => historial.slice(0, hasta).reduce(aplicar, inicial)
function reservar(comprador: string) {                        // el comando decide mirando el estado
  if (reconstruir().estado !== 'DISPONIBLE') return console.log(`rechazado: ${comprador} no puede reservar`)
  historial.push({ tipo: 'Reservado', comprador })
}
reservar('Ana'); reservar('Luis')
historial.push({ tipo: 'Liberado', motivo: 'pago rechazado' })
reservar('Luis'); historial.push({ tipo: 'Vendido', comprador: 'Luis' })
console.log('estado actual:      ', reconstruir())
console.log('después del evento 1:', reconstruir(1))
const foto = { version: 3, estado: reconstruir(3) }           // snapshot: evita repetir los 3 primeros
console.log('desde la foto:      ', historial.slice(foto.version).reduce(aplicar, foto.estado), `(${historial.length - foto.version} evento en vez de ${historial.length})`)
```

Salida:

```text
rechazado: Luis no puede reservar
estado actual:       { estado: 'VENDIDO', comprador: 'Luis' }
después del evento 1: { estado: 'RESERVADO', comprador: 'Ana' }
desde la foto:       { estado: 'VENDIDO', comprador: 'Luis' } (1 evento en vez de 4)
```

El comando de Luis se rechazó mirando el estado reconstruido. Después se le pudo preguntar al sistema **cómo estaba antes** ("después del evento 1") sin haberlo previsto. La foto dio el mismo resultado aplicando un solo evento.

> [!warning] Dos trampas
> - **Al repetir eventos no se repiten sus efectos.** Reconstruir no puede volver a cobrar ni mandar correos: por eso `aplicar` es una función pura.
> - **Publicar eventos no es Event Sourcing.** Si la verdad está en una tabla y además se emite un evento, es arquitectura basada en eventos. Lo es solo si el estado **se deriva** de los eventos.

## Cuándo usarlo y cuándo no

| Usarlo | No usarlo |
|---|---|
| la historia **es** el negocio: contabilidad, inventario, expedientes | solo importa el valor actual |
| hay que auditar o responder "¿cómo estaba el martes?" | el equipo no lo conoce y el plazo es corto |
| varios servicios derivan su propia vista de los mismos hechos | hay obligación de borrar datos personales y no se diseñó cómo |

## Consecuencias

| Ventajas | Costos |
|---|---|
| auditoría completa, sin tablas aparte | consultar es difícil: casi siempre obliga a [[CQRS]] |
| consultas al pasado | los eventos viejos se leen para siempre: hay que versionar su formato |
| evento y estado no pueden contradecirse | con historias largas hacen falta snapshots |
| se pueden crear vistas nuevas con datos viejos | curva de aprendizaje y consistencia eventual en las vistas |

Un error no se corrige editando: se agrega un evento que lo compensa, igual que un asiento contable.

## En la práctica: la Tiquetera

**No usa Event Sourcing.** La verdad está en las tablas de PostgreSQL (`asiento`, `reserva`, orden) y los eventos se emiten con un outbox (ADR-02 y ADR-03). La diferencia se ve con una prueba:

| Si se borran los eventos ya publicados | Se pierde |
|---|---|
| en la Tiquetera | el registro de avisos; los asientos siguen con su estado correcto |
| con Event Sourcing | **el estado mismo** |

Donde sí tendría sentido es en la vida de un asiento (reservado, vencido, liberado, vendido), si el negocio pidiera explicar cada disputa.

## Por qué es arquitectónico y con qué se relaciona

Atiende **un** aspecto (cómo se guarda el estado), pero es de los más difíciles de revertir: cambia los datos, las consultas y la integración con los demás.

| Se relaciona con | Cómo |
|---|---|
| [[CQRS]] | da las vistas para consultar |
| [[Transactional Outbox]] | la otra solución a la doble escritura, sin cambiar cómo se guarda el estado |
| [[Saga]] | sus pasos pueden reaccionar a los eventos guardados |
| [[Memento]] | el snapshot es un Memento del estado |
| [[Command]] | el comando es la **intención**, puede rechazarse; el evento es el **hecho**, ya ocurrió |

---

## Notas relacionadas

- [[Patrones arquitectónicos III]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Cuál es la fuente de verdad en Event Sourcing y cómo se obtiene el estado?
2. ¿Por qué emitir eventos no alcanza para decir que hay Event Sourcing?
3. ¿Para qué sirve un snapshot?
4. ¿Qué diferencia hay entre un comando y un evento?
