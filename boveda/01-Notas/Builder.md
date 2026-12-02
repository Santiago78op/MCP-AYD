---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones creacionales (una página por patrón: Factory Method, Abstract Factory, Singleton, Builder, Prototype) · SourceMaking — Object Pool Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/13-patrones-creacionales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Builder

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: constructor.*

> Permite construir objetos complejos paso a paso. El patrón nos permite producir distintos tipos y representaciones de un objeto empleando el mismo código de construcción.

**El problema.** Un objeto con muchas partes opcionales lleva a dos malas salidas: una subclase por cada combinación, o un **constructor telescópico** con diez parámetros de los que casi todos se pasan vacíos.

**La solución.** Sacar la construcción a un objeto **constructor** con un método por paso; se llaman solo los pasos necesarios. Una clase **directora** opcional guarda recetas: el orden de pasos para configuraciones frecuentes.

## Estructura

```mermaid
classDiagram
    class ConstructorConsulta {
      +de(tabla)
      +seleccionar(campos)
      +donde(filtro)
      +ordenarPor(campo)
      +limitar(n)
      +construir() Consulta
    }
    class Director {
      +masVendidos(b) Consulta
    }
    class Consulta {
      +sql()
    }
    Director ..> ConstructorConsulta : usa
    ConstructorConsulta ..> Consulta : crea
```

| Participante | Rol |
|---|---|
| **Constructora** (`ConstructorConsulta`) | declara e implementa los pasos; entrega el resultado |
| **Producto** (`Consulta`) | el objeto resultante |
| **Directora** (`Director`) | define el orden de los pasos para recetas reutilizables; es opcional |
| **Cliente** | elige constructor y, si quiere, director |

## Implementación

```typescript
class Consulta {
  tabla = ''; campos: string[] = ['*']; filtros: string[] = []; orden = ''; limite = 0
  sql() {
    return `SELECT ${this.campos.join(', ')} FROM ${this.tabla}` +
      (this.filtros.length ? ` WHERE ${this.filtros.join(' AND ')}` : '') +
      (this.orden ? ` ORDER BY ${this.orden}` : '') + (this.limite ? ` LIMIT ${this.limite}` : '')
  }
}
class ConstructorConsulta {
  private c = new Consulta()
  de(tabla: string) { this.c.tabla = tabla; return this }
  seleccionar(...campos: string[]) { this.c.campos = campos; return this }
  donde(filtro: string) { this.c.filtros.push(filtro); return this }
  ordenarPor(campo: string) { this.c.orden = campo; return this }
  limitar(n: number) { this.c.limite = n; return this }
  construir() { const r = this.c; this.c = new Consulta(); return r }
}
class Director {                                   // recetas reutilizables
  masVendidos(b: ConstructorConsulta) { return b.de('libros').seleccionar('titulo', 'ventas').ordenarPor('ventas DESC').limitar(3).construir() }
}
const b = new ConstructorConsulta()
console.log(b.de('libros').construir().sql())
console.log(b.de('libros').seleccionar('titulo').donde('precio < 100').donde('stock > 0').construir().sql())
console.log(new Director().masVendidos(b).sql())
```

Salida:

```text
SELECT * FROM libros
SELECT titulo FROM libros WHERE precio < 100 AND stock > 0
SELECT titulo, ventas FROM libros ORDER BY ventas DESC LIMIT 3
```

Cada método devuelve `this`, lo que permite **encadenar** (interfaz fluida). `construir()` entrega el producto y deja el constructor listo para otro.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Hay un constructor con muchos parámetros opcionales | se usan solo los pasos necesarios |
| Se quieren distintas representaciones con pasos parecidos | misma interfaz de pasos, constructores distintos |
| Hay que armar un árbol **Composite** u otro objeto complejo | permite construir de forma recursiva sin exponer el producto a medio hacer |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| construcción paso a paso, diferida o recursiva | varias clases nuevas |
| el mismo código de construcción sirve para varias representaciones |  |
| aísla la construcción compleja de la lógica de negocio |  |

## Relación con otros patrones

- **Abstract Factory** devuelve el producto de inmediato; Builder permite pasos intermedios antes de entregarlo.
- Sirve para construir árboles **Composite**.
- Con **Bridge**: la directora hace de abstracción y los constructores de implementaciones.
- Puede implementarse como **Singleton**.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Web | `new URLSearchParams()`, `new Request()`, `FormData` |
| Bases de datos | constructores de consultas de los ORM |
| Pruebas | constructores de datos de prueba: `unLibro().conPrecio(100).agotado().construir()` |

En JavaScript, un objeto de opciones con valores por defecto (`{ limite = 10, orden = 'asc' } = {}`) resuelve el constructor telescópico sin patrón; Builder se justifica cuando además hay **pasos, orden o validación**.

---

## Notas relacionadas

- [[Patrones creacionales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Builder y cuál es su idea central?
2. ¿Cuándo conviene usar Builder y cuándo no?
3. ¿Qué costo o desventaja trae Builder?
4. ¿Con qué otro patrón se relaciona o se confunde Builder, y en qué se diferencian?
