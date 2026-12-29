---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Hector Garcia-Molina y Kenneth Salem — Sagas, ACM SIGMOD 1987 (origen) · Chris Richardson — microservices.io (Saga · Database per service) · Hohpe y Woolf — Enterprise Integration Patterns, Process Manager. Ejemplo real: proyecto Tiquetera (Software Avanzado, USAC, diciembre de 2026), ADR-03 y ADR-08'
fecha: 2026-12-28
alias: "sagas, patrón saga, saga orquestada, saga coreografiada, saga orquestada y coreografiada, orquestación de sagas, compensación, transacción compensatoria"
---

# Saga

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-12-28; las salidas son las reales. Es una simulación mínima en memoria: muestra el mecanismo, no es una implementación de producción.

> Una secuencia de **transacciones locales** coordinadas: si un paso falla por una regla de negocio, los anteriores se deshacen con **transacciones compensatorias**.

**El problema.** Una compra toca Inventario, Órdenes y Pagos, y cada uno tiene su base. No hay un `ROLLBACK` que abarque a los tres.

**La solución.** Cada servicio confirma su parte por separado. Para cada paso que haya que poder deshacer se escribe la operación que lo compensa: *reservar* se compensa con *liberar*, *cobrar* con *reembolsar*.

> [!warning] La trampa: compensar no es deshacer
> Un `ROLLBACK` hace como que nunca pasó. Una compensación es **otra operación, posterior y visible**: el reembolso aparece en el estado de cuenta, y mientras tanto otros pudieron ver el dato intermedio. A la saga le falta la **I** de ACID (aislamiento).

## Las dos formas de coordinarla

**Orquestada:** un coordinador conoce los pasos y dice qué sigue.

```mermaid
sequenceDiagram
    participant O as Orquestador (Órdenes)
    participant I as Inventario
    participant P as Pagos
    O->>I: consultar reserva
    I-->>O: activa
    O->>P: cobrar
    P-->>O: PagoRechazado
    O->>I: liberar reserva (compensación)
    O->>O: cancelar la orden
```

**Coreografiada:** no hay coordinador; cada servicio reacciona al evento del anterior.

```mermaid
flowchart LR
    O["Órdenes"] -->|OrdenCreada| P["Pagos"]
    P -->|PagoAprobado| I["Inventario<br/>confirma"]
    P -->|PagoRechazado| J["Inventario<br/>libera"]
    I -->|AsientoVendido| N["Órdenes<br/>completa"]
    J -->|AsientoLiberado| C["Órdenes<br/>cancela"]
```

La coreografiada es la **misma compra imaginada de otra forma**: `AsientoVendido` y `AsientoLiberado` son eventos inventados para el ejemplo.

| | Orquestada | Coreografiada |
|---|---|---|
| Dónde está el flujo | en una sola clase | repartido entre los servicios |
| Entender en qué quedó una compra | se le pregunta al orquestador | hay que seguir los eventos |
| Acoplamiento | el orquestador conoce a todos | cada uno conoce solo los eventos |
| Agregar un paso | se cambia el orquestador | se suscribe otro servicio, con riesgo de ciclos |
| Riesgo | que el orquestador absorba la lógica de los demás | que nadie sepa cuál es el flujo completo |
| Conviene | muchos pasos o muchas compensaciones | dos o tres pasos simples |

El orquestador es el *Process Manager* de Hohpe y Woolf: una unidad central que guarda el estado de la secuencia y decide el paso siguiente.

## Implementación (orquestada)

```typescript
type Orden = { id: string; estado: 'PENDIENTE' | 'PAGADA' | 'CANCELADA' }
const asiento = { estado: 'RESERVADO' as 'RESERVADO' | 'VENDIDO' | 'DISPONIBLE' }
const inventario = {                                          // cada operación es una transacción local
  confirmar() { asiento.estado = 'VENDIDO' },
  liberar() { asiento.estado = 'DISPONIBLE' },                // compensación
}
class OrquestadorCompra {                                     // el único que conoce los pasos
  orden: Orden
  constructor(id: string) { this.orden = { id, estado: 'PENDIENTE' } }
  recibir(evento: 'PagoAprobado' | 'PagoRechazado') {
    if (this.orden.estado !== 'PENDIENTE') { console.log(`  ${evento} repetido: no cambia nada`); return }
    if (evento === 'PagoAprobado') { inventario.confirmar(); this.orden.estado = 'PAGADA' }
    else { inventario.liberar(); this.orden.estado = 'CANCELADA' }
    console.log(`  ${evento}: orden=${this.orden.estado} asiento=${asiento.estado}`)
  }
}
console.log('compra 1'); const c1 = new OrquestadorCompra('1'); c1.recibir('PagoAprobado'); c1.recibir('PagoAprobado')
asiento.estado = 'RESERVADO'
console.log('compra 2'); const c2 = new OrquestadorCompra('2'); c2.recibir('PagoRechazado'); c2.recibir('PagoRechazado')
```

Salida:

```text
compra 1
  PagoAprobado: orden=PAGADA asiento=VENDIDO
  PagoAprobado repetido: no cambia nada
compra 2
  PagoRechazado: orden=CANCELADA asiento=DISPONIBLE
  PagoRechazado repetido: no cambia nada
```

Cada evento llegó dos veces y el segundo no cambió nada: el estado de la orden hace **idempotente** al paso.

## Cuándo usarla y cuándo no

| Usarla | No usarla |
|---|---|
| la operación cruza servicios con bases separadas | todo está en una base: una transacción local es más simple y más segura |
| cada paso tiene una compensación con sentido para el negocio | hay un paso que no se puede compensar y no se lo puede dejar al final |
| se acepta un estado intermedio ("pago pendiente") | el negocio exige que nadie vea estados intermedios |

## Consecuencias

| Ventajas | Costos |
|---|---|
| consistencia entre servicios sin transacción distribuida | cada compensación se diseña y se prueba a mano |
| ningún servicio retiene bloqueos esperando a otro | sin aislamiento: otra saga puede ver datos a medias |
| el flujo sobrevive a caídas si su estado se guarda | el cliente recibe la respuesta final después: hay que consultar o avisar |

Contra la falta de aislamiento se usan estados explícitos: `PENDIENTE_PAGO` o `RESERVADO` le dicen a los demás que ese dato todavía no es definitivo.

## En la práctica: la Tiquetera

El ADR-03 eligió la **orquestada**: `OrquestadorCompra`, en el módulo de Órdenes.

| Lo que recibe | Lo que hace |
|---|---|
| orden nueva | verifica la reserva y guarda la orden `PENDIENTE_PAGO` con `OrdenCreada` en el outbox |
| `PagoAprobado` | confirma la reserva (asiento `VENDIDO`), marca la orden `PAGADA` y pide el boleto |
| `PagoRechazado` | **compensa**: libera la reserva y cancela la orden |
| `ReservaExpirada` | cancela la orden pendiente |
| `BoletoEmitido` | marca la orden `COMPLETADA` |

- La coreografiada se descartó porque reparte el flujo y no era la variante asignada al grupo. El ADR reconoce que tiene menos acoplamiento.
- La reserva **vence a los 10 minutos**. Es la salida para una saga trabada: si Pagos nunca contesta, el asiento vuelve a la venta (ADR-08).

## Por qué es arquitectónico y con qué se relaciona

Atiende **un** aspecto (la consistencia entre servicios), pero define qué mensajes intercambian y qué estados tienen que mostrar todos los participantes.

| Se relaciona con | Cómo |
|---|---|
| [[Transactional Outbox]] | asegura que cada paso avise |
| [[State]] | el orquestador es una máquina de estados |
| [[Command]] | la compensación es el *deshacer* de Command llevado a servicios |
| [[Mediator]] | orquestar es mediar entre servicios; coreografiar se parece a [[Observer]] |
| [[Arquitectura orientada a servicios]] | la clase nombra ahí los *motores de orquestación/coreografía* |
| [[Arquitectura de microservicios]] | la base por servicio es la que crea el problema |

---

## Notas relacionadas

- [[Patrones arquitectónicos III]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Por qué una compensación no es lo mismo que un `ROLLBACK`?
2. Compará saga orquestada y coreografiada: ¿dónde está el flujo en cada una?
3. ¿Qué propiedad de ACID pierde una saga y cómo se compensa esa falta?
4. En la Tiquetera, ¿qué pasa con el asiento si Pagos nunca contesta?
