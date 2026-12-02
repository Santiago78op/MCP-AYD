---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (Mediator, Memento, State, Visitor) · SourceMaking — Interpreter · SourceMaking — Null Object Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/16-patrones-de-comportamiento-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Memento

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: recuerdo, instantánea (*snapshot*).*

> Permite guardar y restaurar el estado previo de un objeto sin revelar los detalles de su implementación.

**El problema.** Un editor con "deshacer" necesita guardar copias de su estado. Si otro objeto las arma, tiene que leer campos privados: o se rompe la **encapsulación**, o no se puede copiar.

**La solución.** Que la copia la haga **el dueño del estado**. La *originadora* produce un **memento**, un objeto inmutable que solo ella sabe leer. La *cuidadora* guarda los mementos y decide cuándo restaurar, pero únicamente ve metadatos.

## Estructura

```mermaid
classDiagram
    class Editor {
      -texto
      -cursor
      +escribir(t)
      +guardar() Recuerdo
      +restaurar(r)
    }
    class Recuerdo {
      -texto
      -cursor
      +fecha
      +resumen
    }
    class HistorialEditor {
      -pila Recuerdo[]
      +respaldar()
      +deshacer()
    }
    Editor ..> Recuerdo : crea y lee
    HistorialEditor o--> Recuerdo : guarda
    HistorialEditor --> Editor
```

| Participante | Rol |
|---|---|
| **Originadora** (`Editor`) | crea instantáneas de su estado y se restaura desde ellas |
| **Memento** (`Recuerdo`) | la instantánea; **inmutable** |
| **Cuidadora** (`HistorialEditor`) | sabe cuándo guardar y cuándo restaurar; no ve el contenido |

## Implementación

```typescript
class Recuerdo {                                     // inmutable; solo el editor lee su contenido
  #texto: string; #cursor: number; readonly fecha: string
  constructor(texto: string, cursor: number) { this.#texto = texto; this.#cursor = cursor; this.fecha = 'ahora' }
  static abrir(r: Recuerdo) { return { texto: r.#texto, cursor: r.#cursor } }
  get resumen() { return `${this.#texto.length} caracteres` }       // metadatos para la cuidadora
}
class Editor {                                       // originadora
  private texto = ''; private cursor = 0
  escribir(t: string) { this.texto += t; this.cursor = this.texto.length }
  guardar(): Recuerdo { return new Recuerdo(this.texto, this.cursor) }
  restaurar(r: Recuerdo) { const e = Recuerdo.abrir(r); this.texto = e.texto; this.cursor = e.cursor }
  ver() { return `"${this.texto}" (cursor ${this.cursor})` }
}
class HistorialEditor {                              // cuidadora: guarda sin mirar adentro
  private pila: Recuerdo[] = []; private editor: Editor
  constructor(editor: Editor) { this.editor = editor }
  respaldar() { this.pila.push(this.editor.guardar()) }
  deshacer() { const r = this.pila.pop(); if (r) this.editor.restaurar(r) }
  listar() { return this.pila.map(r => r.resumen) }
}
const ed = new Editor(); const hist = new HistorialEditor(ed)
hist.respaldar(); ed.escribir('Hola'); hist.respaldar(); ed.escribir(', mundo'); console.log(ed.ver(), hist.listar())
hist.deshacer(); console.log(ed.ver()); hist.deshacer(); console.log(ed.ver())
```

Salida:

```text
"Hola, mundo" (cursor 11) [ '0 caracteres', '4 caracteres' ]
"Hola" (cursor 4)
"" (cursor 0)
```

El historial puede listar "0 caracteres, 4 caracteres" (metadatos) pero no leer el texto: los campos son privados (`#`) y solo se abren por un método pensado para el editor.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Hay que producir instantáneas del estado para poder volver atrás | deshacer, transacciones |
| El acceso directo a los campos del objeto violaría su encapsulación | el propio objeto hace su copia |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| instantáneas sin romper la encapsulación | consume **mucha memoria** si se guarda seguido |
| la originadora queda simple: el historial lo lleva la cuidadora | la cuidadora debe saber cuándo descartar mementos viejos |
|  | en lenguajes dinámicos no se puede garantizar que el memento quede intacto |

## Relación con otros patrones

- Con **Command**: el comando ejecuta y el memento guarda el estado previo para deshacer.
- Con **Iterator**: guardar el punto del recorrido.
- **Prototype** es una alternativa más simple si el objeto es sencillo y no tiene recursos externos.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Editores | el historial de deshacer |
| Interfaz | el borrador de un formulario guardado en `localStorage`; restaurar la posición de desplazamiento |
| React | como el estado es inmutable, **cada estado anterior ya es un memento**: guardar la referencia alcanza (*29-react-estado-e-interactividad* (segundo cerebro)) |
| Bases de datos | puntos de guardado de una transacción |

---

## Notas relacionadas

- [[Patrones de comportamiento II]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Memento y cuál es su idea central?
2. ¿Cuándo conviene usar Memento y cuándo no?
3. ¿Qué costo o desventaja trae Memento?
4. ¿Con qué otro patrón se relaciona o se confunde Memento, y en qué se diferencian?
