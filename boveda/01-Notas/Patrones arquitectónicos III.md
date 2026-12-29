---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — síntesis de las ocho fichas de la familia y de Arquitectura de microservicios; las fuentes (Richardson, Fowler, Nygard, Cockburn, Hohpe y Woolf, entre otras) están en cada ficha'
fecha: 2026-12-28
alias: "patrones de sistemas distribuidos, patrones de microservicios, patrones fuera de la lista de 13, patrones de resiliencia, patrones de consistencia"
---

# Patrones arquitectónicos III

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

## Qué cubre

Ocho patrones que **no están en la lista de 13 de la clase**, y que aparecen al separar un sistema en servicios. Los de la lista están en [[Patrones arquitectónicos I]] y [[Patrones arquitectónicos II]]. La agrupación por grupo es una lectura propia.

| Grupo | Patrón | Pregunta que responde | Atributo de calidad |
|---|---|---|---|
| Datos y consistencia | [[Transactional Outbox]] | ¿cómo guardo y aviso sin perder el aviso? | fiabilidad |
| Datos y consistencia | [[Saga]] | ¿cómo mantengo consistentes varias bases? | fiabilidad |
| Datos y consistencia | [[CQRS]] | ¿y si leer y escribir necesitan modelos distintos? | rendimiento, escalabilidad |
| Datos y consistencia | [[Event Sourcing]] | ¿cómo guardo también la historia? | trazabilidad |
| Resiliencia | [[Bulkhead]] | ¿cómo evito que un destino agote todo? | disponibilidad |
| Resiliencia | [[Contrapresión]] | ¿qué hago si llega más de lo que puedo? | disponibilidad, rendimiento |
| Estructura y evolución | [[Arquitectura hexagonal]] | ¿cómo separo la lógica de la tecnología? | mantenibilidad |
| Estructura y evolución | [[Strangler Fig]] | ¿cómo reemplazo un sistema sin apagarlo? | mantenibilidad, disponibilidad |

El **estilo** en el que se juntan casi todos es [[Arquitectura de microservicios]], pero la hexagonal, CQRS y Event Sourcing sirven también en un monolito.

---

## Cómo encajan entre sí

```mermaid
flowchart LR
    C["Cliente"] --> F["Fachada<br/>Strangler Fig +<br/>Contrapresión"]
    F --> M["Monolito"]
    F --> O["Órdenes<br/>hexagonal, orquesta la Saga"]
    O -->|"Bulkhead + Circuit Breaker"| P["Pagos"]
    O --> BO[("Base + Outbox")]
    BO -->|relevo| K["Bus de eventos"]
    K --> P
    K --> V[("Vista de lectura<br/>CQRS")]
```

El dibujo es un esquema para ubicarlos, no la arquitectura de un sistema concreto.

## Cómo distinguirlos

| Se confunden | La diferencia |
|---|---|
| **Outbox y Store and forward** | los dos guardan y reenvían; el outbox guarda el mensaje **en la transacción del negocio** |
| **Outbox y Event Sourcing** | en el outbox la verdad es la tabla y el evento es un aviso; en Event Sourcing la verdad **son** los eventos |
| **CQRS y Event Sourcing** | CQRS separa modelos; Event Sourcing cambia qué se guarda. Uno no obliga al otro, aunque Event Sourcing casi siempre pide CQRS |
| **Saga y transacción distribuida (2PC)** | 2PC confirma todo junto; la saga confirma por partes y **compensa** |
| **Bulkhead y Circuit Breaker** | el primero limita cuánto se gasta en un destino; el segundo deja de llamarlo |
| **Bulkhead y Contrapresión** | uno acota lo que sale; la otra, lo que entra |
| **Hexagonal y capas** | adentro y afuera, contra arriba y abajo |
| **Strangler Fig y API Gateway** | el gateway es permanente; Strangler es un **proceso** de migración que suele usar uno |

## De los drivers a los patrones

| Escenario de calidad | Patrón |
|---|---|
| "si el broker cae 10 minutos, no se pierde ninguna orden" | Transactional Outbox |
| "si el pago se rechaza, el asiento vuelve a la venta en menos de 1 minuto" | Saga |
| "si Pagos se cuelga, el catálogo sigue respondiendo en menos de 1 segundo" | Bulkhead + Circuit Breaker |
| "con el doble de la carga prevista, el p95 de lo aceptado no pasa de 300 ms" | Contrapresión |
| "se puede saber el estado de un expediente en cualquier fecha" | Event Sourcing |
| "se migra un módulo por mes sin cortar el servicio" | Strangler Fig |

Los números son ejemplos inventados para mostrar la forma del escenario ([[Escenarios de calidad]]).

---

## Notas relacionadas

- [[Patrones arquitectónicos]] — lo que dio la clase
- [[Patrones arquitectónicos I]] · [[Patrones arquitectónicos II]] — la lista de 13
- [[Tácticas y patrones arquitectónicos]] — de dónde sale la relación con los atributos de calidad
- [[Drivers arquitectónicos]]

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué diferencia hay entre Outbox y Event Sourcing si los dos usan eventos?
2. ¿Cuáles de estos patrones sirven también en un monolito?
3. ¿Qué limita Bulkhead, qué limita Contrapresión y qué hace Circuit Breaker?
