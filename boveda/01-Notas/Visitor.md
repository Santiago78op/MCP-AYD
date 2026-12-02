---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (Mediator, Memento, State, Visitor) · SourceMaking — Interpreter · SourceMaking — Null Object Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/16-patrones-de-comportamiento-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Visitor

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: visitante.*

> Permite separar algoritmos de los objetos sobre los que operan.

**El problema.** Un grafo geográfico con nodos de varias clases (ciudad, industria, lugar turístico). Piden exportarlo a XML, pero las clases de nodo están en producción y no conviene tocarlas; además mañana pedirán otro formato.

**La solución.** Poner el comportamiento nuevo en una clase **visitante** con un método por cada clase de elemento. Cada elemento tiene un `aceptar(visitante)` que llama al método que le corresponde: es el **doble despacho**. El elemento elige el método; el visitante, la operación.

## Estructura

```mermaid
classDiagram
    class Elemento {
      <<interface>>
      +aceptar(v)
    }
    class Visitante {
      <<interface>>
      +visitarLibro(l)
      +visitarRevista(r)
      +visitarColeccion(c)
    }
    Elemento <|.. Libro
    Elemento <|.. Revista
    Elemento <|.. Coleccion
    Visitante <|.. Total
    Visitante <|.. ExportarXml
    Coleccion o--> Elemento
    Elemento ..> Visitante : aceptar
```

| Participante | Rol |
|---|---|
| **Visitante** | un método de visita por cada clase de elemento |
| **Visitantes concretos** (`Total`, `ExportarXml`) | una operación cada uno, con su versión para cada clase |
| **Elemento** | declara `aceptar` |
| **Elementos concretos** | su `aceptar` llama al método de visita que les toca |
| **Cliente** | una colección u objeto complejo que recibe visitantes |

## Implementación

```typescript
interface Visitante<R> { visitarLibro(l: Libro): R; visitarRevista(r: Revista): R; visitarColeccion(c: Coleccion): R }
interface Elemento { aceptar<R>(v: Visitante<R>): R }
class Libro implements Elemento {
  titulo: string; precio: number; paginas: number
  constructor(titulo: string, precio: number, paginas: number) { this.titulo = titulo; this.precio = precio; this.paginas = paginas }
  aceptar<R>(v: Visitante<R>) { return v.visitarLibro(this) }             // doble despacho: el elemento elige el método
}
class Revista implements Elemento {
  titulo: string; precio: number
  constructor(titulo: string, precio: number) { this.titulo = titulo; this.precio = precio }
  aceptar<R>(v: Visitante<R>) { return v.visitarRevista(this) }
}
class Coleccion implements Elemento {
  nombre: string; items: Elemento[]
  constructor(nombre: string, items: Elemento[]) { this.nombre = nombre; this.items = items }
  aceptar<R>(v: Visitante<R>) { return v.visitarColeccion(this) }
}
// Dos operaciones nuevas sin tocar Libro, Revista ni Coleccion
class Total implements Visitante<number> {
  visitarLibro(l: Libro) { return l.precio } visitarRevista(r: Revista) { return r.precio * 0.9 }
  visitarColeccion(c: Coleccion): number { return c.items.reduce((t, i) => t + i.aceptar(this), 0) }
}
class ExportarXml implements Visitante<string> {
  visitarLibro(l: Libro) { return `<libro paginas="${l.paginas}">${l.titulo}</libro>` }
  visitarRevista(r: Revista) { return `<revista>${r.titulo}</revista>` }
  visitarColeccion(c: Coleccion): string { return `<coleccion nombre="${c.nombre}">${c.items.map(i => i.aceptar(this)).join('')}</coleccion>` }
}
const col = new Coleccion('Verano', [new Libro('Rayuela', 120, 600), new Revista('Orsai', 50), new Coleccion('Cuentos', [new Libro('Ficciones', 95, 200)])])
console.log(col.aceptar(new Total())); console.log(col.aceptar(new ExportarXml()))
```

Salida:

```text
260
<coleccion nombre="Verano"><libro paginas="600">Rayuela</libro><revista>Orsai</revista><coleccion nombre="Cuentos"><libro paginas="200">Ficciones</libro></coleccion></coleccion>
```

Se agregaron **dos operaciones** (total con descuento a revistas, y exportación) sin modificar `Libro`, `Revista` ni `Coleccion`. La colección delega en sus hijos: el visitante recorre un Composite.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Hay que ejecutar una operación sobre todos los elementos de una estructura compleja | un árbol con clases distintas |
| Se quiere limpiar la lógica de negocio de comportamientos auxiliares | exportar, validar, medir van a visitantes |
| Un comportamiento solo tiene sentido en algunas clases de la jerarquía | el visitante implementa solo esas |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| comportamiento nuevo sin tocar las clases | **cada clase de elemento nueva obliga a actualizar todos los visitantes** |
| varias versiones de un comportamiento juntas en una clase | los visitantes pueden no tener acceso a lo privado de los elementos |
| puede acumular información mientras recorre |  |

## Relación con otros patrones

- Es una versión potente de **Command**: ejecuta operaciones sobre objetos de distintas clases.
- Opera sobre árboles **Composite**.
- Con **Iterator**: recorrer y aplicar.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Compiladores | recorrer el árbol de sintaxis: linters, formateadores, transpiladores (Babel, ESLint) |
| Documentos | exportar el mismo árbol a HTML, PDF y texto |
| Análisis | medir, validar o indexar una estructura sin ensuciarla |

**La regla para decidir:** Visitor conviene cuando las **clases son estables y las operaciones cambian**. Si lo que cambia son las clases, es el patrón equivocado.

En TypeScript, una unión discriminada con un `switch` exhaustivo logra lo mismo con menos ceremonia: la función es el visitante y el compilador avisa si falta un caso.

---

## Notas relacionadas

- [[Patrones de comportamiento II]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Visitor y cuál es su idea central?
2. ¿Cuándo conviene usar Visitor y cuándo no?
3. ¿Qué costo o desventaja trae Visitor?
4. ¿Con qué otro patrón se relaciona o se confunde Visitor, y en qué se diferencian?
