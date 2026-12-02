---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones creacionales (una página por patrón: Factory Method, Abstract Factory, Singleton, Builder, Prototype) · SourceMaking — Object Pool Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/13-patrones-creacionales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Prototype

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: prototipo, clon.*

> Permite copiar objetos existentes sin que el código dependa de sus clases.

**El problema.** Copiar un objeto "desde afuera" choca con dos cosas: los campos privados no se ven, y hay que conocer la clase concreta, cuando muchas veces solo se conoce una interfaz.

**La solución.** Delegar la copia **al propio objeto**: una interfaz con un método `clonar`. Como el objeto se copia a sí mismo, tiene acceso a todo su estado y devuelve una instancia de su misma clase.

## Estructura

```mermaid
classDiagram
    class Clonable {
      <<interface>>
      +clonar()
    }
    class Forma {
      +x
      +y
      +color
      +etiquetas
      +clonar() Forma
    }
    class Circulo {
      +radio
      +clonar() Circulo
    }
    Clonable <|.. Forma
    Forma <|-- Circulo
```

| Participante | Rol |
|---|---|
| **Prototipo** (`Clonable`) | declara `clonar` |
| **Prototipo concreto** (`Forma`, `Circulo`) | implementa la copia, incluido lo anidado |
| **Cliente** | copia cualquier objeto que cumpla la interfaz |
| **Registro de prototipos** (opcional) | catálogo de objetos preconfigurados listos para clonar |

## Implementación

```typescript
interface Clonable<T> { clonar(): T }
class Forma implements Clonable<Forma> {
  x: number; y: number; color: string; etiquetas: string[]
  constructor(origen?: Forma) {                     // constructor prototípico
    this.x = origen?.x ?? 0; this.y = origen?.y ?? 0; this.color = origen?.color ?? 'negro'
    this.etiquetas = origen ? [...origen.etiquetas] : []      // copia profunda de lo anidado
  }
  clonar(): Forma { return new Forma(this) }
}
class Circulo extends Forma {
  radio: number
  constructor(origen?: Circulo) { super(origen); this.radio = origen?.radio ?? 1 }
  clonar(): Circulo { return new Circulo(this) }
}
const original = new Circulo(); original.color = 'rojo'; original.radio = 5; original.etiquetas.push('logo')
const formas: Forma[] = [original]
const copia = formas[0].clonar()                    // el cliente no sabe que es un Circulo
copia.etiquetas.push('copia'); copia.x = 10
console.log(copia instanceof Circulo, (copia as Circulo).radio, copia.color)
console.log(original.etiquetas, copia.etiquetas, original.x)
const registro = new Map<string, Forma>([['boton-primario', original]])   // registro de prototipos
console.log(registro.get('boton-primario')!.clonar() !== original)
```

Salida:

```text
true 5 rojo
[ 'logo' ] [ 'logo', 'copia' ] 0
true
```

El cliente tiene una `Forma` y obtiene un `Circulo` con su radio. Las etiquetas de la copia **no** afectan al original porque el arreglo se copió: es la diferencia entre copia superficial y profunda.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| El código no debe depender de las clases concretas de lo que copia | objetos de terceros de los que solo se conoce la interfaz |
| Hay muchas subclases que solo difieren en cómo se inicializan | se reemplazan por prototipos preconfigurados |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| clonar sin acoplarse a clases concretas | clonar objetos con **referencias circulares** es difícil |
| evita repetir código de inicialización |  |
| alternativa a la herencia para manejar configuraciones |  |

## Relación con otros patrones

- Alternativa a **Factory Method** sin herencia.
- **Abstract Factory** puede implementarse con prototipos.
- Ayuda a **Command** a guardar copias de comandos en el historial.
- Sirve para clonar estructuras **Composite** y **Decorator** en vez de reconstruirlas.
- Para estados simples, es una alternativa más sencilla que **Memento**.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| JavaScript | `structuredClone(obj)` (copia profunda), `{ ...obj }` y `[...arr]` (superficial) |
| El DOM | `nodo.cloneNode(true)`, el contenido de `<template>` |
| El lenguaje | la herencia de JavaScript **es** por prototipos: `Object.create(proto)` |
| React | cada actualización de estado crea una copia en vez de mutar (*29-react-estado-e-interactividad* (segundo cerebro)) |

---

## Notas relacionadas

- [[Patrones creacionales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Prototype y cuál es su idea central?
2. ¿Cuándo conviene usar Prototype y cuándo no?
3. ¿Qué costo o desventaja trae Prototype?
4. ¿Con qué otro patrón se relaciona o se confunde Prototype, y en qué se diferencian?
