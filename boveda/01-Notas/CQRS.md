---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Martin Fowler — CQRS (2011), que lo oyó describir primero a Greg Young · Chris Richardson — microservices.io (CQRS). La relación con la Tiquetera (Software Avanzado, USAC, diciembre de 2026) es análisis propio: ese proyecto no usa CQRS'
fecha: 2026-12-28
alias: "command query responsibility segregation, segregación de responsabilidad de comandos y consultas, separación de comandos y consultas, modelo de lectura, vista materializada"
---

# CQRS

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-12-28; las salidas son las reales. Es una simulación mínima en memoria: muestra el mecanismo, no es una implementación de producción.

> *Command Query Responsibility Segregation*: usar un modelo para **cambiar** la información y otro distinto para **leerla**.

**El problema.** Un solo modelo tiene que cumplir dos trabajos que tiran para lados opuestos. Escribir pide reglas y datos normalizados; leer pide datos ya juntos y resumidos. En una arquitectura de servicios se agrava: la consulta necesita datos que están en bases ajenas y no hay `JOIN` posible.

**La solución.** Separar. Los **comandos** pasan por el modelo con las reglas. Las **consultas** leen una vista armada a medida, que se actualiza con los eventos del lado de comandos.

## Cómo funciona

```mermaid
flowchart LR
    U["Cliente"] -->|comando| C["Modelo de comandos<br/>reglas de negocio"]
    C --> BE[("Base de escritura")]
    C -->|evento| P["Proyección"]
    P --> BL[("Vista de lectura")]
    U -->|consulta| Q["Modelo de consultas"]
    Q --> BL
```

| Participante | Rol |
|---|---|
| **Comando** | pide un cambio; puede ser rechazado |
| **Consulta** | devuelve datos; no cambia nada |
| **Proyección** | escucha los eventos y actualiza la vista |
| **Vista de lectura** | datos desnormalizados para una consulta concreta |

Hay grados. Fowler aclara que los dos modelos **pueden compartir la misma base**: dos bases es la versión más separada, no un requisito.

## Implementación

```typescript
type Evento = { tipo: 'AsientoVendido'; zona: string; precio: number }
const cola: Evento[] = []

// Lado de comandos: protege la regla "un asiento se vende una sola vez"
const vendidos = new Set<string>()
function venderAsiento(asiento: string, zona: string, precio: number) {
  if (vendidos.has(asiento)) return console.log(`comando rechazado: ${asiento} ya está vendido`)
  vendidos.add(asiento); cola.push({ tipo: 'AsientoVendido', zona, precio })
}
// Lado de consultas: una vista ya resumida, sin reglas de negocio
const ventasPorZona = new Map<string, { asientos: number; total: number }>()
function proyectar() {
  for (const e of cola.splice(0)) {
    const v = ventasPorZona.get(e.zona) ?? { asientos: 0, total: 0 }
    ventasPorZona.set(e.zona, { asientos: v.asientos + 1, total: v.total + e.precio })
  }
}
const consultar = (nota: string) => console.log(nota, Object.fromEntries(ventasPorZona))
venderAsiento('A1', 'VIP', 500); venderAsiento('A2', 'VIP', 500); venderAsiento('C7', 'General', 150)
venderAsiento('A1', 'VIP', 500)
consultar('antes de proyectar:  ')
proyectar()
consultar('después de proyectar:')
```

Salida:

```text
comando rechazado: A1 ya está vendido
antes de proyectar:   {}
después de proyectar: {
  VIP: { asientos: 2, total: 1000 },
  General: { asientos: 1, total: 150 }
}
```

La primera consulta devuelve la vista vacía aunque ya hubo tres ventas: esa es la **consistencia eventual**. La consulta no recorre las ventas; lee el resumen ya calculado.

> [!warning] La trampa: CQRS no es Event Sourcing
> Se usan juntos, pero son independientes. CQRS separa **modelos**; [[Event Sourcing]] cambia **qué se guarda**. Se puede tener CQRS con tablas comunes.

## Cuándo usarlo y cuándo no

| Usarlo | No usarlo |
|---|---|
| se lee muchísimo más de lo que se escribe y hay que escalar cada lado aparte | la aplicación es un CRUD |
| una consulta junta datos de varios servicios | el usuario tiene que ver su cambio al instante y no se puede disimular la demora |
| ya se usa Event Sourcing | se aplicaría a **todo** el sistema en vez de a una parte |

Fowler es explícito: para la mayoría de los sistemas CQRS "agrega una complejidad riesgosa", y solo debería usarse en partes concretas. Antes conviene probar una base de reportes o una vista de la propia base.

## Consecuencias

| Ventajas | Costos |
|---|---|
| cada lado se optimiza y se escala por separado | dos modelos que mantener |
| consultas rápidas, sin `JOIN` entre servicios | la vista va atrasada: consistencia eventual |
| el modelo de comandos queda más simple | si la proyección falla, hay que poder reconstruir la vista |
| varias vistas del mismo dato | la proyección debe tolerar eventos repetidos |

## En la práctica: la Tiquetera

**No usa CQRS**, y ninguno de sus ADR lo propone. Sirve para razonar cuándo entraría:

- Reservar un asiento exige bloqueo de fila y reglas estrictas (ADR-02). Un mapa de asientos por zona, consultado por miles de personas, no necesita esa precisión.
- Los eventos ya existen (`ReservaCreada`, `ReservaExpirada`): una proyección podría mantener el conteo por zona.
- El riesgo es mostrar libre un asiento recién tomado. Sería aceptable porque **la regla la aplica el comando**: `ReservarAsiento` lo rechaza igual.

## Por qué es arquitectónico y con qué se relaciona

Atiende **un** aspecto (cómo se lee y se escribe), pero cambiarlo afecta a los clientes, a los datos y a la consistencia que ve el usuario.

| Se relaciona con | Cómo |
|---|---|
| [[Event Sourcing]] | casi siempre lo necesita para poder consultar |
| [[Transactional Outbox]] | entrega los eventos a la proyección sin perderlos |
| [[Data Transfer Object (DTO)]] | la vista de lectura suele devolverse tal cual como DTO |
| [[Command]] | el comando como objeto con intención de negocio |
| [[Observer]] | la proyección observa los cambios del otro lado |

---

## Notas relacionadas

- [[Patrones arquitectónicos III]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué dos trabajos opuestos le pide un sistema a un modelo único?
2. ¿Por qué la primera consulta del ejemplo sale vacía?
3. ¿CQRS obliga a tener dos bases de datos o Event Sourcing?
4. ¿Por qué Fowler recomienda no aplicarlo a todo el sistema?
