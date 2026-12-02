---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (una página por patrón: Iterator, Command, Observer, Template Method, Strategy, Chain of Responsibility) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/15-patrones-de-comportamiento-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Patrones de comportamiento I

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> Fuente: [Refactoring.Guru — Patrones de comportamiento](https://refactoring.guru/es/design-patterns/behavioral-patterns) (una página por patrón: [Iterator](https://refactoring.guru/es/design-patterns/iterator), [Command](https://refactoring.guru/es/design-patterns/command), [Observer](https://refactoring.guru/es/design-patterns/observer), [Template Method](https://refactoring.guru/es/design-patterns/template-method), [Strategy](https://refactoring.guru/es/design-patterns/strategy), [Chain of Responsibility](https://refactoring.guru/es/design-patterns/chain-of-responsibility))
> Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC)
> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.

## Qué resuelven

Los patrones de comportamiento tratan con **algoritmos y con la asignación de responsabilidades** entre objetos. En palabras de la clase de AYD2: procedimientos, responsabilidad y también la **comunicación** entre objetos.

Son doce en la lista del curso; esta nota cubre los seis primeros y [[Patrones de comportamiento II]] los otros seis.

| # | Patrón | Pregunta que responde |
|---|---|---|
| 14 | **Iterator** | ¿cómo recorro una colección sin conocer su estructura? |
| 15 | **Command** | ¿cómo convierto una acción en un objeto que puedo guardar, encolar y deshacer? |
| 16 | **Observer** | ¿cómo aviso a muchos cuando algo cambia, sin conocerlos? |
| 17 | **Template Method** | ¿cómo fijo el esqueleto de un algoritmo y dejo variar los pasos? |
| 18 | **Strategy** | ¿cómo intercambio algoritmos completos? |
| 19 | **Chain of Responsibility** | ¿cómo paso una solicitud por una serie de manejadores? |

El mapa completo y las comparaciones están en [[Patrones de diseño]].

---


## Cómo distinguirlos

| Se confunden | La diferencia |
|---|---|
| **Strategy y Template Method** | los dos varían un algoritmo. Strategy lo cambia **entero**, por composición y en ejecución; Template Method cambia **pasos**, por herencia y al escribir la clase |
| **Strategy y Command** | Strategy: varias formas de hacer **lo mismo**. Command: **una** operación convertida en objeto para guardarla, encolarla o deshacerla |
| **Observer y Chain of Responsibility** | Observer avisa a **todos**; la cadena pasa de uno en uno y puede **cortar** |
| **Command y Observer** | el comando sabe a quién va dirigido; el notificador no sabe quién lo escucha |
| **Chain of Responsibility y Decorator** | misma forma encadenada; el decorador siempre delega, el manejador puede no hacerlo |

Las cuatro maneras de conectar a quien pide con quien responde:

| Patrón | Conexión |
|---|---|
| **Chain of Responsibility** | en fila: la solicitud pasa hasta que alguien la atiende |
| **Command** | uno a uno, por medio de un objeto |
| **Mediator** | todos hablan con un intermediario |
| **Observer** | uno avisa a todos los suscritos |

---

## Patrones de esta familia

- [[Iterator]]
- [[Command]]
- [[Observer]]
- [[Template Method]]
- [[Strategy]]
- [[Chain of Responsibility]]

## Notas relacionadas

- [[Patrones de diseño]]

## Preguntas de repaso

*Generadas por un agente a partir de esta nota.*

1. ¿Qué tienen en común los patrones de esta familia?
2. Elegí dos patrones de la familia que se confundan y explicá en qué se diferencian.
3. Para cada patrón de la familia, ¿qué pregunta de diseño responde?
