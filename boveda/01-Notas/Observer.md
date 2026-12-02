---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (una página por patrón: Iterator, Command, Observer, Template Method, Strategy, Chain of Responsibility) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/15-patrones-de-comportamiento-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Observer

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: observador, publicación-suscripción, *listener*.*

> Permite definir un mecanismo de suscripción para notificar a varios objetos sobre cualquier evento que le suceda al objeto que están observando.

**El problema.** Un cliente espera un producto. O va todos los días a la tienda a preguntar (trabajo inútil), o la tienda avisa a **todos** sus clientes de cada novedad (ruido para los que no les interesa).

**La solución.** El objeto con estado interesante, el **notificador**, guarda una lista de **suscriptores** y ofrece métodos para sumarse y darse de baja. Cuando pasa algo, recorre la lista y llama a un método común. No sabe quiénes son.

## Estructura

```mermaid
classDiagram
    class Notificador {
      -suscriptores Set
      +suscribir(s)
      +notificar(dato)
    }
    class Suscriptor {
      <<interface>>
      +actualizar(dato)
    }
    class Inventario {
      +cambios Notificador
      +fijar(libro, n)
    }
    Inventario *--> Notificador
    Notificador o--> Suscriptor : avisa
    Suscriptor <|.. Vista
    Suscriptor <|.. Alerta
```

| Participante | Rol |
|---|---|
| **Notificador** | guarda la lista y recorre avisando |
| **Interfaz suscriptora** | el método que el notificador llama |
| **Suscriptores concretos** | reaccionan al aviso |
| **Cliente** | crea a unos y otros y los registra |

## Implementación

```typescript
type Suscriptor<T> = (dato: T) => void
class Notificador<T> {
  private suscriptores = new Set<Suscriptor<T>>()
  suscribir(s: Suscriptor<T>) { this.suscriptores.add(s); return () => { this.suscriptores.delete(s) } }
  notificar(dato: T) { this.suscriptores.forEach(s => s(dato)) }
}
class Inventario {
  readonly cambios = new Notificador<{ libro: string; stock: number }>()
  private stock = new Map<string, number>()
  fijar(libro: string, n: number) { this.stock.set(libro, n); this.cambios.notificar({ libro, stock: n }) }
}
const inv = new Inventario()
const baja = inv.cambios.suscribir(e => console.log(`  [vista]  ${e.libro}: ${e.stock} en stock`))
inv.cambios.suscribir(e => { if (e.stock === 0) console.log(`  [alerta] ${e.libro} agotado`) })
inv.fijar('Rayuela', 3); inv.fijar('Rayuela', 0)
baja()                                              // la vista se da de baja
inv.fijar('Ficciones', 0)
```

Salida:

```text
  [vista]  Rayuela: 3 en stock
  [vista]  Rayuela: 0 en stock
  [alerta] Rayuela agotado
  [alerta] Ficciones agotado
```

`suscribir` devuelve la función para **darse de baja**. Después de llamarla, la vista ya no recibe el tercer cambio y la alerta sí.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Un cambio en un objeto obliga a cambiar otros, y ese conjunto no se conoce de antemano o varía | los interesados se suscriben solos |
| Unos objetos deben observar a otros solo por un tiempo o en ciertos casos | la lista es dinámica |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| suscriptores nuevos sin tocar al notificador | los suscriptores se notifican en un **orden no garantizado** |
| las relaciones se establecen en ejecución | una suscripción sin baja es una **fuga de memoria** |
|  | cadenas de avisos difíciles de seguir |

## Relación con otros patrones

- Con **Mediator** la diferencia es de intención: el mediador elimina las dependencias mutuas entre un grupo de componentes; el observador crea conexiones unidireccionales dinámicas. Un mediador puede implementarse con Observer.
- **Chain of Responsibility** pasa la solicitud por una fila hasta que alguien la atiende; Observer la entrega a **todos**.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| El DOM | `addEventListener` y `removeEventListener` |
| Estado reactivo | almacenes, señales, Nano Stores (*25-radar-de-frameworks-frontend* (segundo cerebro)) |
| React | el contexto: todos los que lo leen se actualizan; la limpieza de un efecto es la baja (*31-react-efectos-refs-y-hooks* (segundo cerebro)) |
| AYD2 | el **modelo activo** de MVC: el modelo lleva un registro de las vistas y les avisa cuando los datos cambian ([[Arquitectura de llamada y retorno]]). A escala de sistema es el estilo publicación-suscripción, y los **webhooks** |

---

## Notas relacionadas

- [[Patrones de comportamiento I]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Observer y cuál es su idea central?
2. ¿Cuándo conviene usar Observer y cuándo no?
3. ¿Qué costo o desventaja trae Observer?
4. ¿Con qué otro patrón se relaciona o se confunde Observer, y en qué se diferencian?
