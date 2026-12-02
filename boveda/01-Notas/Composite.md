---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones estructurales (una página por patrón: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/14-patrones-estructurales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Composite

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: objeto compuesto, árbol de objetos.*

> Permite componer objetos en estructuras de árbol y trabajar con esas estructuras como si fueran objetos individuales.

**El problema.** Un pedido contiene productos y cajas; las cajas contienen productos y más cajas. Calcular el total exige conocer el anidamiento y la clase de cada cosa.

**La solución.** Una **interfaz común** para productos y cajas. El producto devuelve su precio; la caja le pregunta a cada hijo y suma. El cliente llama al mismo método sin saber si tiene una hoja o un árbol entero.

## Estructura

```mermaid
classDiagram
    class Componente {
      <<interface>>
      +precio()
      +describir()
    }
    class Producto {
      +precio()
    }
    class Caja {
      -hijos Componente[]
      +agregar(c)
      +precio()
    }
    Componente <|.. Producto
    Componente <|.. Caja
    Caja o--> Componente : contiene
```

| Participante | Rol |
|---|---|
| **Componente** | interfaz común a simples y compuestos |
| **Hoja** (`Producto`) | sin hijos; hace el trabajo real |
| **Contenedor** (`Caja`) | tiene hijos y **delega** en ellos, de forma recursiva |
| **Cliente** | usa todo por la interfaz |

## Implementación

```typescript
interface Componente { precio(): number; describir(sangria?: string): string }
class Producto implements Componente {
  private nombre: string; private valor: number
  constructor(nombre: string, valor: number) { this.nombre = nombre; this.valor = valor }
  precio() { return this.valor }
  describir(s = '') { return `${s}${this.nombre} Q${this.valor}` }
}
class Caja implements Componente {
  private hijos: Componente[] = []; private nombre: string; private empaque: number
  constructor(nombre: string, empaque = 0) { this.nombre = nombre; this.empaque = empaque }
  agregar(...c: Componente[]) { this.hijos.push(...c); return this }
  precio(): number { return this.empaque + this.hijos.reduce((t, h) => t + h.precio(), 0) }      // recursivo
  describir(s = ''): string { return [`${s}${this.nombre} (Q${this.precio()})`, ...this.hijos.map(h => h.describir(s + '  '))].join('\n') }
}
const pedido = new Caja('Pedido', 5).agregar(
  new Producto('Libro', 120),
  new Caja('Caja regalo', 10).agregar(new Producto('Marcapáginas', 15), new Producto('Lámpara', 80)),
)
console.log(pedido.describir())
const total = (c: Componente) => c.precio()          // el cliente trata igual a hoja y a contenedor
console.log(total(pedido), total(new Producto('Suelto', 9)))
```

Salida:

```text
Pedido (Q230)
  Libro Q120
  Caja regalo (Q105)
    Marcapáginas Q15
    Lámpara Q80
230 9
```

La función `total` recibe un `Componente` y funciona igual con el pedido completo y con un producto suelto.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| El modelo central es un **árbol** | elementos simples y contenedores anidables |
| El cliente debe tratar igual a simples y compuestos | sin preguntar por la clase concreta |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| árboles complejos manejados con polimorfismo y recursión | cuesta definir una interfaz común si los tipos difieren mucho |
| tipos nuevos de elemento sin romper lo existente | la interfaz tiende a generalizarse demasiado |

## Relación con otros patrones

- **Builder** construye árboles Composite.
- **Chain of Responsibility**: una hoja pasa la solicitud hacia arriba por sus padres.
- **Iterator** los recorre; **Visitor** ejecuta una operación sobre todo el árbol.
- Las hojas pueden ser **Flyweight**.
- **Decorator** se parece, pero tiene **un solo** hijo y agrega responsabilidades en vez de sumar resultados.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| El DOM | un `<ul>` y un `<li>` responden a la misma API de nodo |
| React | el árbol de componentes; `children` (*28-react-componentes-y-jsx* (segundo cerebro)) |
| Atomic Design | organismos hechos de moléculas y átomos (*07-atomic-design* (segundo cerebro)) |
| Sistemas | carpetas y archivos, menús con submenús |
| AYD2 | aparece junto a Singleton y Factory Method en el dibujo de la clase, como subcomponente dentro de un componente |

---

## Notas relacionadas

- [[Patrones estructurales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Composite y cuál es su idea central?
2. ¿Cuándo conviene usar Composite y cuándo no?
3. ¿Qué costo o desventaja trae Composite?
4. ¿Con qué otro patrón se relaciona o se confunde Composite, y en qué se diferencian?
