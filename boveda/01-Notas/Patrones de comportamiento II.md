---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (Mediator, Memento, State, Visitor) · SourceMaking — Interpreter · SourceMaking — Null Object Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/16-patrones-de-comportamiento-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Patrones de comportamiento II

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> Fuente: [Refactoring.Guru — Patrones de comportamiento](https://refactoring.guru/es/design-patterns/behavioral-patterns) ([Mediator](https://refactoring.guru/es/design-patterns/mediator), [Memento](https://refactoring.guru/es/design-patterns/memento), [State](https://refactoring.guru/es/design-patterns/state), [Visitor](https://refactoring.guru/es/design-patterns/visitor)) · [SourceMaking — Interpreter](https://sourcemaking.com/design_patterns/interpreter) · [SourceMaking — Null Object](https://sourcemaking.com/design_patterns/null_object)
> Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC)
> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.

## Qué cubre

Los seis patrones de comportamiento que siguen a [[Patrones de comportamiento I]] en la lista del curso.

| # | Patrón | Pregunta que responde |
|---|---|---|
| 20 | **Interpreter** | ¿cómo evalúo frases de un lenguaje pequeño? |
| 21 | **Mediator** | ¿cómo evito que muchos objetos se conozcan todos entre sí? |
| 22 | **Memento** | ¿cómo guardo y restauro el estado de un objeto sin exponerlo? |
| 23 | **Null Object** | ¿cómo evito preguntar por `null` en todas partes? |
| 24 | **State** | ¿cómo cambio el comportamiento de un objeto según su estado? |
| 25 | **Visitor** | ¿cómo agrego operaciones a una estructura sin tocar sus clases? |

Dos de ellos no están en Refactoring.Guru: **Interpreter** (sí está en GoF) y **Null Object** (lo agrega la lista del curso).

---


## Cómo distinguirlos

| Se confunden | La diferencia |
|---|---|
| **State y Strategy** | misma estructura. Los estados se conocen y **cambian solos**; la estrategia la elige el **cliente** y no cambia sola |
| **Mediator y Observer** | el mediador conoce a todos y **decide**; el notificador avisa sin saber a quién |
| **Mediator y Facade** | los componentes conocen al mediador y le hablan; el subsistema no sabe que la fachada existe |
| **Memento y Command** | el memento guarda **estado**; el comando guarda **una operación**. Para deshacer se usan juntos |
| **Memento y Prototype** | los dos copian; el memento además protege la encapsulación y se usa para volver atrás |
| **Visitor e Iterator** | uno aporta la operación; el otro, el recorrido |
| **Null Object y Proxy** | el nulo reemplaza a un objeto ausente; el proxy controla el acceso a uno que existe |
| **Interpreter y Composite** | el intérprete **es** un Composite con una operación `interpretar` |

### La pregunta de examen sobre State

| | State | Strategy |
|---|---|---|
| Qué varía | el comportamiento según la situación del objeto | el algoritmo que se usa |
| Quién cambia el objeto delegado | el propio estado, al terminar una operación | el cliente, desde afuera |
| ¿Se conocen entre sí? | sí: un estado crea al siguiente | no |
| Diagrama UML natural | máquina de estados | clases |
| En AutoRent | los seis estados de la reserva | las tres tarifas |

---

## Patrones de esta familia

- [[Interpreter]]
- [[Mediator]]
- [[Memento]]
- [[Null Object]]
- [[State]]
- [[Visitor]]

## Notas relacionadas

- [[Patrones de diseño]]

## Preguntas de repaso

*Generadas por un agente a partir de esta nota.*

1. ¿Qué tienen en común los patrones de esta familia?
2. Elegí dos patrones de la familia que se confundan y explicá en qué se diferencian.
3. Para cada patrón de la familia, ¿qué pregunta de diseño responde?
