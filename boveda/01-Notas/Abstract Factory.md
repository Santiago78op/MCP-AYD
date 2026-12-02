---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones creacionales (una página por patrón: Factory Method, Abstract Factory, Singleton, Builder, Prototype) · SourceMaking — Object Pool Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/13-patrones-creacionales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Abstract Factory

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: fábrica abstracta.*

> Permite producir familias de objetos relacionados sin especificar sus clases concretas.

**El problema.** Una tienda de muebles vende sillas, sofás y mesas en variantes Moderna, Victoriana y Art Decó. Hay que crear muebles que **combinen** entre sí y poder agregar variantes sin tocar el código existente.

**La solución.** Una interfaz por tipo de producto, y una **fábrica abstracta** con un método de creación por cada uno. Cada variante tiene su fábrica concreta, que solo devuelve productos de esa familia. El cliente trabaja con interfaces.

## Estructura

```mermaid
classDiagram
    class FabricaUI {
      <<interface>>
      +crearBoton() Boton
      +crearCasilla() Casilla
    }
    class FabricaClara
    class FabricaOscura
    class Boton {
      <<interface>>
    }
    class Casilla {
      <<interface>>
    }
    FabricaUI <|.. FabricaClara
    FabricaUI <|.. FabricaOscura
    Boton <|.. BotonClaro
    Boton <|.. BotonOscuro
    Casilla <|.. CasillaClara
    Casilla <|.. CasillaOscura
    FabricaClara ..> BotonClaro
    FabricaClara ..> CasillaClara
    FabricaOscura ..> BotonOscuro
    FabricaOscura ..> CasillaOscura
```

| Participante | Rol |
|---|---|
| **Productos abstractos** (`Boton`, `Casilla`) | una interfaz por tipo de producto |
| **Productos concretos** | implementaciones agrupadas por variante |
| **Fábrica abstracta** (`FabricaUI`) | un método de creación por producto |
| **Fábricas concretas** | una por variante; devuelven solo productos de su familia |
| **Cliente** (`pantalla`) | usa fábrica y productos por sus interfaces |

## Implementación

```typescript
interface Boton { pintar(): string }
interface Casilla { pintar(): string }
interface FabricaUI { crearBoton(): Boton; crearCasilla(): Casilla }

class BotonClaro implements Boton { pintar() { return '[ botón claro ]' } }
class CasillaClara implements Casilla { pintar() { return '( ) casilla clara' } }
class BotonOscuro implements Boton { pintar() { return '[ botón oscuro ]' } }
class CasillaOscura implements Casilla { pintar() { return '( ) casilla oscura' } }

class FabricaClara implements FabricaUI { crearBoton() { return new BotonClaro() } crearCasilla() { return new CasillaClara() } }
class FabricaOscura implements FabricaUI { crearBoton() { return new BotonOscuro() } crearCasilla() { return new CasillaOscura() } }

function pantalla(f: FabricaUI) { return `${f.crearBoton().pintar()} ${f.crearCasilla().pintar()}` }   // solo interfaces

const tema: string = 'oscuro'
console.log(pantalla(tema === 'oscuro' ? new FabricaOscura() : new FabricaClara()))
console.log(pantalla(new FabricaClara()))
```

Salida:

```text
[ botón oscuro ] ( ) casilla oscura
[ botón claro ] ( ) casilla clara
```

La fábrica se elige **una vez**, al iniciar. A partir de ahí es imposible mezclar un botón claro con una casilla oscura.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| El código trabaja con varias familias de productos relacionados y no debe depender de sus clases concretas | las familias pueden no conocerse de antemano o cambiar |
| Una clase acumula muchos métodos fábrica que opacan su responsabilidad | se extraen a una fábrica propia |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| garantiza que los productos de una fábrica son compatibles entre sí | muchas interfaces y clases nuevas |
| evita el acoplamiento con productos concretos | agregar un **tipo de producto** nuevo obliga a tocar todas las fábricas |
| variantes nuevas sin tocar el cliente |  |

## Relación con otros patrones

- Se construye sobre **Factory Method**; también puede usar **Prototype**.
- **Builder** arma paso a paso; Abstract Factory devuelve el producto de inmediato.
- Alternativa a **Facade** cuando solo se quiere ocultar cómo se crean los objetos de un subsistema.
- Con **Bridge**: cuando ciertas abstracciones solo funcionan con ciertas implementaciones.
- Las fábricas suelen ser **Singleton**.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Temas de interfaz | componentes claros u oscuros que no se mezclan |
| Multiplataforma | controles para web, iOS y Android con la misma interfaz |
| Persistencia | una fábrica de repositorios por motor de base de datos |

En CSS el mismo efecto se logra sin clases: los **tokens semánticos** cambian todos juntos con el tema (*27-tailwind-tema-y-sistema-de-diseno* (segundo cerebro)).

---

## Notas relacionadas

- [[Patrones creacionales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Abstract Factory y cuál es su idea central?
2. ¿Cuándo conviene usar Abstract Factory y cuándo no?
3. ¿Qué costo o desventaja trae Abstract Factory?
4. ¿Con qué otro patrón se relaciona o se confunde Abstract Factory, y en qué se diferencian?
