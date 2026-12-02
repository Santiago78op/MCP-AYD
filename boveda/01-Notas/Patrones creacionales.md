---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones creacionales (una página por patrón: Factory Method, Abstract Factory, Singleton, Builder, Prototype) · SourceMaking — Object Pool Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/13-patrones-creacionales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Patrones creacionales

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> Fuente: [Refactoring.Guru — Patrones creacionales](https://refactoring.guru/es/design-patterns/creational-patterns) (una página por patrón: [Factory Method](https://refactoring.guru/es/design-patterns/factory-method), [Abstract Factory](https://refactoring.guru/es/design-patterns/abstract-factory), [Singleton](https://refactoring.guru/es/design-patterns/singleton), [Builder](https://refactoring.guru/es/design-patterns/builder), [Prototype](https://refactoring.guru/es/design-patterns/prototype)) · [SourceMaking — Object Pool](https://sourcemaking.com/design_patterns/object_pool)
> Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC)
> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.

## Qué resuelven

Los patrones creacionales **controlan cómo se crean los objetos**. La idea común: que el código que *usa* un objeto no dependa de la clase concreta que lo *construye*. En palabras de la clase de AYD2: mecanismos que **evitan la creación directa** con `new`.

| # | Patrón | Pregunta que responde |
|---|---|---|
| 1 | **Factory Method** | ¿qué clase concreta instancio? Que lo decida una subclase (o un catálogo) |
| 2 | **Abstract Factory** | ¿cómo creo una **familia** de objetos que combinan entre sí? |
| 3 | **Singleton** | ¿cómo garantizo que exista **una sola** instancia? |
| 4 | **Builder** | ¿cómo armo un objeto complejo **paso a paso**? |
| 5 | **Prototype** | ¿cómo **copio** un objeto sin conocer su clase? |
| 6 | **Object Pool** | ¿cómo **reutilizo** objetos caros en vez de crearlos de nuevo? |

La numeración es la de la lista de 25 del curso. El mapa completo, las comparaciones y cómo elegir están en [[Patrones de diseño]].

---


## Cómo distinguirlos

| Si lo que querés es… | Patrón |
|---|---|
| que una subclase o un catálogo decida **qué clase** crear | Factory Method |
| crear **varios objetos que combinan** | Abstract Factory |
| armar un objeto con **muchas opciones**, en pasos | Builder |
| **copiar** uno que ya existe | Prototype |
| que haya **uno solo** | Singleton |
| **reusar** objetos caros | Object Pool |

| Se confunden | La diferencia |
|---|---|
| Factory Method y Abstract Factory | el primero es **un método** que crea **un** producto; la segunda es **un objeto** que crea **una familia** |
| Abstract Factory y Builder | la fábrica entrega el producto de inmediato; el constructor lo arma en pasos |
| Singleton y Flyweight | uno solo y mutable, contra muchos compartidos e inmutables |
| Object Pool y Flyweight | prestado a uno por vez, contra compartido por todos a la vez |

---

## Patrones de esta familia

- [[Factory Method]]
- [[Abstract Factory]]
- [[Singleton]]
- [[Builder]]
- [[Prototype]]
- [[Object Pool]]

## Notas relacionadas

- [[Patrones de diseño]]

## Preguntas de repaso

*Generadas por un agente a partir de esta nota.*

1. ¿Qué tienen en común los patrones de esta familia?
2. Elegí dos patrones de la familia que se confundan y explicá en qué se diferencian.
3. Para cada patrón de la familia, ¿qué pregunta de diseño responde?
