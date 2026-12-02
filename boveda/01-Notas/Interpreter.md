---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (Mediator, Memento, State, Visitor) · SourceMaking — Interpreter · SourceMaking — Null Object Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/16-patrones-de-comportamiento-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Interpreter

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: intérprete.* Está en GoF; Refactoring.Guru no lo incluye.

> Dado un lenguaje, define una representación de su gramática junto con un intérprete que usa esa representación para interpretar frases del lenguaje.

**El problema.** Hay una clase de problemas que se repite dentro de un dominio acotado: reglas de precio, filtros, fórmulas, permisos. Programar cada caso a mano no escala; si el dominio se pudiera expresar como un **lenguaje**, cada caso sería una frase.

**La solución.** Cada regla de la gramática es una **clase**. Las reglas que se componen de otras (*no terminales*) guardan referencias a sus partes; las *terminales* son las hojas. Todas implementan `interpretar(contexto)`. Una frase es un **árbol** de esos objetos, y evaluarla es recorrerlo.

## Estructura

```mermaid
classDiagram
    class Expresion {
      <<interface>>
      +interpretar(ctx)
      +texto()
    }
    Expresion <|.. Numero
    Expresion <|.. Variable
    Expresion <|.. Suma
    Expresion <|.. Producto
    Suma o--> Expresion : a, b
    Producto o--> Expresion : a, b
```

| Participante | Rol |
|---|---|
| **Expresión abstracta** | declara `interpretar` |
| **Expresiones terminales** (`Numero`, `Variable`) | las hojas de la gramática |
| **Expresiones no terminales** (`Suma`, `Producto`) | reglas compuestas; interpretan a sus partes |
| **Contexto** | la información global: aquí, el valor de cada variable |
| **Cliente** | arma el árbol de la frase y lo evalúa |

## Implementación

```typescript
// Gramática:  expr := numero | variable | expr '+' expr | expr '*' expr
type Contexto = Record<string, number>
interface Expresion { interpretar(ctx: Contexto): number; texto(): string }
class Numero implements Expresion {                                     // terminal
  private n: number; constructor(n: number) { this.n = n }
  interpretar() { return this.n } texto() { return String(this.n) }
}
class Variable implements Expresion {                                   // terminal
  private nombre: string; constructor(nombre: string) { this.nombre = nombre }
  interpretar(ctx: Contexto) { if (!(this.nombre in ctx)) throw new Error(`Variable '${this.nombre}' sin definir`); return ctx[this.nombre] }
  texto() { return this.nombre }
}
class Suma implements Expresion {                                       // no terminal
  private a: Expresion; private b: Expresion; constructor(a: Expresion, b: Expresion) { this.a = a; this.b = b }
  interpretar(ctx: Contexto) { return this.a.interpretar(ctx) + this.b.interpretar(ctx) }
  texto() { return `(${this.a.texto()} + ${this.b.texto()})` }
}
class Producto implements Expresion {                                   // no terminal
  private a: Expresion; private b: Expresion; constructor(a: Expresion, b: Expresion) { this.a = a; this.b = b }
  interpretar(ctx: Contexto) { return this.a.interpretar(ctx) * this.b.interpretar(ctx) }
  texto() { return `(${this.a.texto()} * ${this.b.texto()})` }
}
// total = precio * cantidad + envio
const regla = new Suma(new Producto(new Variable('precio'), new Variable('cantidad')), new Variable('envio'))
console.log(regla.texto(), '=', regla.interpretar({ precio: 120, cantidad: 2, envio: 25 }))
console.log(regla.texto(), '=', regla.interpretar({ precio: 95, cantidad: 1, envio: 0 }))
const doble = new Producto(new Variable('precio'), new Numero(2))
console.log(doble.texto(), '=', doble.interpretar({ precio: 95 }))
try { new Variable('iva').interpretar({}) } catch (e) { console.log((e as Error).message) }
```

Salida:

```text
((precio * cantidad) + envio) = 265
((precio * cantidad) + envio) = 95
(precio * 2) = 190
Variable 'iva' sin definir
```

La regla `total = precio * cantidad + envio` se armó **una vez** como árbol y se evaluó con dos contextos distintos. La regla es un dato: se podría guardar en la base y cambiar sin desplegar código.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Hay un lenguaje **simple** que interpretar y sus frases se pueden representar como árboles | reglas, fórmulas, filtros |
| La gramática es chica | con gramáticas grandes la cantidad de clases se vuelve inmanejable |
| La eficiencia no es crítica | los intérpretes eficientes compilan a otra forma |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| la gramática es fácil de cambiar y extender: una clase por regla | **no escala** a gramáticas complejas; para eso hay generadores de analizadores |
| las reglas pasan a ser datos configurables | lento frente a un lenguaje compilado |

## Relación con otros patrones

- El árbol de sintaxis es un **Composite**.
- Los símbolos terminales repetidos pueden ser **Flyweight**.
- El árbol se recorre con **Iterator** y se le agregan operaciones con **Visitor**.
- **State** puede definir los contextos del análisis.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Lenguajes pequeños | expresiones regulares, SQL, selectores de CSS, plantillas |
| Reglas de negocio | promociones, descuentos y permisos configurables por un administrador |
| Filtros | el constructor de filtros de una tabla, guardado como árbol |

Es el menos usado de los 23: casi siempre conviene una librería de análisis existente. Lo que hay que saber para el curso es **qué es** y que su estructura es un Composite.

---

## Notas relacionadas

- [[Patrones de comportamiento II]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Interpreter y cuál es su idea central?
2. ¿Cuándo conviene usar Interpreter y cuándo no?
3. ¿Qué costo o desventaja trae Interpreter?
4. ¿Con qué otro patrón se relaciona o se confunde Interpreter, y en qué se diferencian?
