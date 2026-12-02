---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones estructurales (una página por patrón: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/14-patrones-estructurales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Patrones estructurales

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> Fuente: [Refactoring.Guru — Patrones estructurales](https://refactoring.guru/es/design-patterns/structural-patterns) (una página por patrón: [Adapter](https://refactoring.guru/es/design-patterns/adapter), [Bridge](https://refactoring.guru/es/design-patterns/bridge), [Composite](https://refactoring.guru/es/design-patterns/composite), [Decorator](https://refactoring.guru/es/design-patterns/decorator), [Facade](https://refactoring.guru/es/design-patterns/facade), [Flyweight](https://refactoring.guru/es/design-patterns/flyweight), [Proxy](https://refactoring.guru/es/design-patterns/proxy))
> Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC)
> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.

## Qué resuelven

Los patrones estructurales explican **cómo ensamblar objetos y clases en estructuras más grandes** sin perder flexibilidad. En palabras de la clase de AYD2: cómo se **relacionan las clases** entre sí para dar componentes más flexibles y extensibles.

Casi todos usan la misma herramienta: **composición en vez de herencia**. Un objeto guarda una referencia a otro y le delega trabajo.

| # | Patrón | Pregunta que responde |
|---|---|---|
| 7 | **Adapter** | ¿cómo uso algo cuya interfaz no calza con la mía? |
| 8 | **Bridge** | ¿cómo evito una subclase por cada combinación de dos dimensiones? |
| 9 | **Composite** | ¿cómo trato igual a un objeto y a un árbol de objetos? |
| 10 | **Decorator** | ¿cómo agrego comportamiento sin tocar la clase ni heredar? |
| 11 | **Facade** | ¿cómo doy una entrada simple a un subsistema complicado? |
| 12 | **Flyweight** | ¿cómo sostengo cientos de miles de objetos casi iguales? |
| 13 | **Proxy** | ¿cómo controlo el acceso a un objeto sin que el cliente lo note? |

El mapa completo y las comparaciones están en [[Patrones de diseño]].

---


## Cómo distinguirlos

Cuatro de estos patrones **envuelven** un objeto y se construyen casi igual. Lo que cambia es qué pasa con la interfaz y para qué.

| Patrón | Interfaz hacia el cliente | Intención |
|---|---|---|
| **Adapter** | **distinta** a la del envuelto | hacer compatible algo que ya existe |
| **Decorator** | la **misma**, o ampliada | agregar comportamiento; se apila |
| **Proxy** | la **misma** | controlar el acceso |
| **Facade** | **nueva** y más simple | ocultar un subsistema entero |

| Se confunden | La diferencia |
|---|---|
| Decorator y Proxy | al decorador lo compone el cliente y agrega funciones; el proxy se administra solo y controla el acceso |
| Adapter y Facade | uno envuelve **un** objeto y respeta una interfaz que el cliente ya espera; la otra envuelve **muchos** y define la interfaz |
| Adapter y Bridge | Adapter arregla después; Bridge se planifica antes |
| Composite y Decorator | muchos hijos y suma de resultados, contra un hijo y comportamiento agregado |
| Facade y Mediator | el subsistema ignora a la fachada; los componentes conocen al mediador |
| Flyweight y Singleton | varias instancias inmutables compartidas, contra una sola mutable |

---

## Patrones de esta familia

- [[Adapter]]
- [[Bridge]]
- [[Composite]]
- [[Decorator]]
- [[Facade]]
- [[Flyweight]]
- [[Proxy]]

## Notas relacionadas

- [[Patrones de diseño]]

## Preguntas de repaso

*Generadas por un agente a partir de esta nota.*

1. ¿Qué tienen en común los patrones de esta familia?
2. Elegí dos patrones de la familia que se confundan y explicá en qué se diferencian.
3. Para cada patrón de la familia, ¿qué pregunta de diseño responde?
