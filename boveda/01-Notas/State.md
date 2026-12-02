---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (Mediator, Memento, State, Visitor) · SourceMaking — Interpreter · SourceMaking — Null Object Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/16-patrones-de-comportamiento-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# State

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: estado.*

> Permite a un objeto alterar su comportamiento cuando su estado interno cambia. Parece como si el objeto cambiara su clase.

**El problema.** Una **máquina de estados finitos**: el objeto está en uno de un número fijo de estados, se comporta distinto en cada uno y pasa de uno a otro según reglas. Escrita con `if` o `switch`, cada operación repite el mismo condicional sobre el estado, y cada estado nuevo obliga a tocar todas.

**La solución.** Una **clase por estado**, con el comportamiento propio de ese estado. El objeto original, el *contexto*, guarda una referencia al estado actual y le delega todo. Para cambiar de estado se reemplaza ese objeto.

## Estructura

```mermaid
classDiagram
    class Reserva {
      -estado EstadoReserva
      +cambiar(e)
      +proponer()
      +aceptar()
      +rechazar()
      +entregar()
      +finalizar()
    }
    class EstadoReserva {
      <<abstract>>
      +nombre
      +proponer(r)
      +aceptar(r)
      +rechazar(r)
      +entregar(r)
      +finalizar(r)
    }
    Reserva o--> EstadoReserva : estado actual
    EstadoReserva <|-- Solicitada
    EstadoReserva <|-- Propuesta
    EstadoReserva <|-- Aceptada
    EstadoReserva <|-- EnRenta
    EstadoReserva <|-- Rechazada
    EstadoReserva <|-- Finalizada
```

| Participante | Rol |
|---|---|
| **Contexto** (`Reserva`) | guarda el estado actual y le delega; expone cómo cambiarlo |
| **Estado** (`EstadoReserva`) | declara las operaciones que dependen del estado |
| **Estados concretos** | implementan lo propio de cada uno e **inician las transiciones** |

## Implementación

```typescript
abstract class EstadoReserva {
  abstract readonly nombre: string
  // Por defecto, toda operación es ilegal: cada estado sobrescribe solo lo que permite
  proponer(_r: Reserva): void { this.ilegal('proponer') }
  aceptar(_r: Reserva): void { this.ilegal('aceptar') }
  rechazar(_r: Reserva): void { this.ilegal('rechazar') }
  entregar(_r: Reserva): void { this.ilegal('entregar') }
  finalizar(_r: Reserva): void { this.ilegal('finalizar') }
  private ilegal(op: string): never { throw new Error(`No se puede ${op} una reserva en estado ${this.nombre}`) }
}
class Solicitada extends EstadoReserva { readonly nombre = 'SOLICITADA'; proponer(r: Reserva) { r.cambiar(new Propuesta()) } }
class Propuesta extends EstadoReserva {
  readonly nombre = 'PROPUESTA'
  aceptar(r: Reserva) { r.cambiar(new Aceptada()) }
  rechazar(r: Reserva) { r.cambiar(new Rechazada()) }
}
class Aceptada extends EstadoReserva { readonly nombre = 'ACEPTADA'; entregar(r: Reserva) { r.cambiar(new EnRenta()) } }
class EnRenta extends EstadoReserva { readonly nombre = 'EN_RENTA'; finalizar(r: Reserva) { r.cambiar(new Finalizada()) } }
class Rechazada extends EstadoReserva { readonly nombre = 'RECHAZADA' }      // terminal: hereda todo como ilegal
class Finalizada extends EstadoReserva { readonly nombre = 'FINALIZADA' }

class Reserva {                                      // contexto: ni un if sobre el estado
  private estado: EstadoReserva = new Solicitada()
  cambiar(e: EstadoReserva) { this.estado = e }
  get nombre() { return this.estado.nombre }
  proponer() { this.estado.proponer(this) } aceptar() { this.estado.aceptar(this) } rechazar() { this.estado.rechazar(this) }
  entregar() { this.estado.entregar(this) } finalizar() { this.estado.finalizar(this) }
}
const res = new Reserva(); const pasos = [res.nombre]
res.proponer(); pasos.push(res.nombre); res.aceptar(); pasos.push(res.nombre); res.entregar(); pasos.push(res.nombre)
console.log(pasos.join(' → '))
try { res.aceptar() } catch (e) { console.log((e as Error).message) }
res.finalizar(); console.log(res.nombre)
try { res.proponer() } catch (e) { console.log((e as Error).message) }
```

Salida:

```text
SOLICITADA → PROPUESTA → ACEPTADA → EN_RENTA
No se puede aceptar una reserva en estado EN_RENTA
FINALIZADA
No se puede proponer una reserva en estado FINALIZADA
```

Es el diseño de tu Práctica 1. Tres cosas para notar:

- La clase base **rechaza por defecto** las cinco operaciones; cada estado redefine solo las que le son legales.
- Por eso un estado terminal (`Rechazada`, `Finalizada`) es una línea: hereda todo como ilegal.
- `Reserva` no tiene **ni un `if`** sobre el estado: cinco métodos de una línea que delegan.

```mermaid
stateDiagram-v2
    [*] --> SOLICITADA
    SOLICITADA --> PROPUESTA : proponer
    PROPUESTA --> ACEPTADA : aceptar
    PROPUESTA --> RECHAZADA : rechazar
    ACEPTADA --> EN_RENTA : entregar
    EN_RENTA --> FINALIZADA : finalizar
    RECHAZADA --> [*]
    FINALIZADA --> [*]
```

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| El objeto se comporta distinto según su estado, hay muchos estados y su código cambia seguido | cada estado se toca por separado |
| Una clase está contaminada con condicionales enormes sobre el valor de sus campos | cada rama pasa a un método de una clase de estado |
| Hay mucho código duplicado entre estados y transiciones parecidos | se factoriza en una clase base |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| el código de cada estado queda en su clase | **excesivo** si hay pocos estados o casi no cambian |
| estados nuevos sin tocar los existentes ni el contexto |  |
| el contexto se libra de los condicionales |  |

## Relación con otros patrones

- Es una **extensión de Strategy**. Los dos delegan por composición; la diferencia: las estrategias no se conocen entre sí, los **estados sí** y disparan las transiciones.
- Comparte estructura con **Bridge** y **Adapter**.
- Los estados sin datos propios pueden ser **Flyweight** o **Singleton**.
- Un estado que no hace nada es un **Null Object**.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Interfaz | un botón que pasa por reposo, cargando, éxito y error; un asistente por pasos |
| React y TypeScript | la **unión discriminada** es este patrón verificado por el compilador: un estado nuevo marca todas las vistas que no lo contemplan (*36-typescript-patrones-y-errores* (segundo cerebro)) |
| Dominio | pedidos, pagos, tickets, documentos con flujo de aprobación |
| **Tu Práctica 1 de AYD2 (AutoRent)** | seis estados de la reserva y cero condicionales en `Reserva`. Como el estado no tiene datos, en la base se guarda su **código** y `EstadoReserva.crear()` reconstruye el objeto: Factory Method parametrizado. Las mismas reglas están espejadas en los `CHECK` del esquema |

> **State frente a Strategy**, en una frase: en State el objeto **está** en una situación y el propio patrón decide la siguiente; en Strategy el objeto **usa** un algoritmo que alguien eligió desde afuera. Una reserva pasa sola de Solicitada a Propuesta; nunca "pasa" de tarifa diaria a semanal.

---

## Notas relacionadas

- [[Patrones de comportamiento II]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve State y cuál es su idea central?
2. ¿Cuándo conviene usar State y cuándo no?
3. ¿Qué costo o desventaja trae State?
4. ¿Con qué otro patrón se relaciona o se confunde State, y en qué se diferencian?
