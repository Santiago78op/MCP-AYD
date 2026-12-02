---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones creacionales (una página por patrón: Factory Method, Abstract Factory, Singleton, Builder, Prototype) · SourceMaking — Object Pool Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/13-patrones-creacionales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Factory Method

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: método fábrica, constructor virtual.*

> Proporciona una interfaz para la creación de objetos en una superclase, mientras permite a las subclases alterar el tipo de objetos que se crearán.

**El problema.** Una aplicación de logística nació con camiones y la clase `Camion` quedó nombrada por todo el código. Sumar barcos obliga a tocar cada lugar que hace `new Camion()` y llena el código de condicionales por tipo de transporte.

**La solución.** Reemplazar las llamadas directas a `new` por la llamada a un **método fábrica**. La clase base usa el producto solo a través de su interfaz; cada subclase sobrescribe el método y decide qué clase concreta devolver.

## Estructura

```mermaid
classDiagram
    class Logistica {
      <<abstract>>
      +planificar()
      #crearTransporte()* Transporte
    }
    class LogisticaTerrestre {
      #crearTransporte() Transporte
    }
    class LogisticaMaritima {
      #crearTransporte() Transporte
    }
    class Transporte {
      <<interface>>
      +entregar()
    }
    Logistica <|-- LogisticaTerrestre
    Logistica <|-- LogisticaMaritima
    Transporte <|.. Camion
    Transporte <|.. Barco
    Logistica ..> Transporte : usa
    LogisticaTerrestre ..> Camion : crea
    LogisticaMaritima ..> Barco : crea
```

| Participante | Rol |
|---|---|
| **Producto** (`Transporte`) | interfaz común de lo que se crea |
| **Productos concretos** (`Camion`, `Barco`) | las implementaciones |
| **Creadora** (`Logistica`) | declara el método fábrica y contiene la lógica que usa el producto |
| **Creadoras concretas** | sobrescriben el método fábrica |

## Implementación

```typescript
interface Transporte { entregar(): string }
class Camion implements Transporte { entregar() { return 'por carretera, en una caja' } }
class Barco implements Transporte { entregar() { return 'por mar, en un contenedor' } }

abstract class Logistica {
  protected abstract crearTransporte(): Transporte           // el método fábrica
  planificar(): string { return `Entrega ${this.crearTransporte().entregar()}` }   // no nombra clases concretas
}
class LogisticaTerrestre extends Logistica { protected crearTransporte() { return new Camion() } }
class LogisticaMaritima extends Logistica { protected crearTransporte() { return new Barco() } }

// Variante parametrizada (la de la práctica AutoRent): un solo método y un catálogo
const CATALOGO: Record<string, () => Transporte> = { CAMION: () => new Camion(), BARCO: () => new Barco() }
function crear(codigo: string): Transporte {
  const fabrica = CATALOGO[codigo]
  if (!fabrica) throw new Error(`No existe el transporte '${codigo}'`)
  return fabrica()
}

console.log(new LogisticaTerrestre().planificar())
console.log(new LogisticaMaritima().planificar())
console.log(crear('BARCO').entregar())
try { crear('DRAGON') } catch (e) { console.log((e as Error).message) }
```

Salida:

```text
Entrega por carretera, en una caja
Entrega por mar, en un contenedor
por mar, en un contenedor
No existe el transporte 'DRAGON'
```

`planificar()` no nombra ninguna clase concreta. La segunda mitad es la **variante parametrizada** que el propio GoF describe: un solo método que recibe un identificador y consulta un catálogo. Pedir algo que no está en el catálogo falla; agregarlo es tocar **solo** el catálogo.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| No se conocen de antemano los tipos exactos con los que trabajará el código | separa la construcción del uso |
| Se quiere que los usuarios de una librería o framework puedan extender sus componentes | sobrescriben el método fábrica sin tocar el resto |
| Se quiere reutilizar objetos existentes en vez de crear siempre uno nuevo | el método puede devolver uno de una caché |
| El tipo viene como texto desde una base o una configuración | variante parametrizada |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| evita el acoplamiento entre creador y productos concretos | más clases: una creadora por producto |
| el código de creación queda en un solo lugar (responsabilidad única) | rinde más cuando ya existe una jerarquía de creadoras |
| productos nuevos sin modificar el código existente (abierto/cerrado) |  |

## Relación con otros patrones

- Muchos diseños **empiezan** con Factory Method y evolucionan hacia Abstract Factory, Prototype o Builder.
- **Abstract Factory** suele implementarse con un conjunto de métodos fábrica.
- Es una **especialización de Template Method**, y puede ser un paso dentro de uno.
- **Prototype** logra lo mismo sin herencia, a cambio de una inicialización más compleja.
- Con **Iterator**: las colecciones devuelven el iterador que les corresponde.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| El DOM | `document.createElement('button')`: se pide por nombre y se recibe el objeto correcto |
| Frameworks | un componente base que define `render()` y deja a las subclases decidir qué crear |
| **Tu Práctica 1 de AYD2 (AutoRent)** | `PlanRenta.calculo()` lee el código guardado en la base y devuelve `TarifaDiaria`, `TarifaSemanal` o `TarifaMensual`; `EstadoReserva.crear()` hace lo mismo con los estados. Es la variante parametrizada: el discriminador ya existía como columna, y una subclase por plan habría duplicado la tabla |

> Una tabla no puede guardar un objeto que solo tiene comportamiento: se guarda el **código** y la fábrica reconstruye el objeto. Es el puente entre una base relacional y un patrón de comportamiento.

---

## Notas relacionadas

- [[Patrones creacionales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Factory Method y cuál es su idea central?
2. ¿Cuándo conviene usar Factory Method y cuándo no?
3. ¿Qué costo o desventaja trae Factory Method?
4. ¿Con qué otro patrón se relaciona o se confunde Factory Method, y en qué se diferencian?
