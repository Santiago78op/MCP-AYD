---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software*, capítulo de patrones arquitectónicos (DTO · DAO · Polling · Webhook · Store and forward) Contraste: Martin Fowler — *Patterns of Enterprise Application Architecture*, Data Transfer Object · Hohpe y Woolf — *Enterprise Integration Patterns*, Guaranteed Delivery · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/17-patrones-arquitectonicos-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Patrones arquitectónicos I

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software*, capítulo de patrones arquitectónicos ([DTO](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/dto) · [DAO](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/dao) · [Polling](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/polling) · [Webhook](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/webhook) · [Store and forward](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/store-and-forward))
> Contraste: Martin Fowler — [*Patterns of Enterprise Application Architecture*, Data Transfer Object](https://martinfowler.com/eaaCatalog/dataTransferObject.html) · Hohpe y Woolf — [*Enterprise Integration Patterns*, Guaranteed Delivery](https://www.enterpriseintegrationpatterns.com/patterns/messaging/GuaranteedMessaging.html) · apuntes de AYD2 (USAC)
> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. Polling y Webhook corren sobre servidores HTTP de verdad.

## Qué son

La clase de AYD2 da una lista de **13 patrones arquitectónicos**. Coincide, en nombres y en orden, con el capítulo de patrones arquitectónicos del libro de Oscar Blancarte, que es la fuente de esta nota.

Un patrón arquitectónico se distingue del de diseño por su **impacto**: *rige la forma de trabajar o comunicarse con otros componentes*, y cambiarlo afecta al componente y a los relacionados ([[Patrones arquitectónicos]]). Cada sección cierra con esa prueba y con el **patrón de diseño** que lo implementa por dentro: es la jerarquía *estilo ⊃ patrón arquitectónico ⊃ patrón de diseño* en casos concretos.

| # | Patrón | Pregunta que responde | Nota |
|---|---|---|---|
| 1 | **DTO** | ¿qué forma tienen los datos que cruzan una frontera? | esta |
| 2 | **DAO** | ¿cómo aíslo el acceso a los datos? | esta |
| 3 | **Polling** | ¿cómo me entero de un cambio si el otro no avisa? | esta |
| 4 | **Webhook** | ¿cómo aviso de un cambio sin que me pregunten? | esta |
| 5 | Load Balance | ¿cómo reparto la carga entre varias instancias? | [[Patrones arquitectónicos II]] |
| 6 | Service Registry | ¿dónde está cada servicio ahora mismo? | [[Patrones arquitectónicos II]] |
| 7 | Service Discovery | ¿cómo encuentra un cliente a un servicio? | [[Patrones arquitectónicos II]] |
| 8 | API Gateway | ¿por dónde entran los clientes? | [[Patrones arquitectónicos II]] |
| 9 | Access Token | ¿cómo demuestro quién soy en cada petición? | [[Patrones arquitectónicos II]] |
| 10 | SSO | ¿cómo entro a varias aplicaciones con un solo inicio de sesión? | [[Patrones arquitectónicos II]] |
| 11 | **Store and forward** | ¿cómo garantizo que un mensaje llegue? | esta |
| 12 | Circuit Breaker | ¿cómo evito que una falla se propague? | [[Patrones arquitectónicos II]] |
| 13 | Log aggregation | ¿cómo sigo una petición entre muchos servicios? | [[Patrones arquitectónicos II]] |

Esta nota agrupa los cinco de **integración y comunicación**: cómo viajan los datos entre capas y entre sistemas. La categoría de cada uno es una lectura propia; la clase solo da la lista.

---


## Cómo distinguirlos

| Se confunden | La diferencia |
|---|---|
| **DTO y entidad** | la entidad refleja la tabla y vive en el servidor; el DTO es el contrato de lo que viaja |
| **DTO y DAO** | el DTO **es** un dato; el DAO **accede** a los datos. El DAO suele devolver entidades, y el servicio las convierte a DTO |
| **Polling y Webhook** | quién inicia: el interesado pregunta, o el proveedor avisa |
| **Webhook y Store and forward** | el webhook avisa; el almacenamiento garantiza que el aviso no se pierda. Se usan juntos |
| **Webhook y Observer** | la misma idea: Observer entre objetos de un proceso, Webhook entre sistemas por HTTP |

## Para el examen

| Pregunta | Respuesta |
|---|---|
| ¿DTO es de diseño o arquitectónico? | arquitectónico: define cómo se comunican los componentes; cambiarlo afecta a emisor y receptores |
| ¿En qué capa vive el DAO? | en la de datos; es la interfaz que usa la de negocio |
| ¿Qué patrón es lo inverso de Polling? | Webhook |
| ¿Cuál garantiza que un mensaje no se pierda? | Store and forward |

---

## Patrones de esta familia

- [[Data Transfer Object (DTO)]]
- [[Data Access Object (DAO)]]
- [[Polling]]
- [[Webhook]]
- [[Store and forward]]

## Notas relacionadas

- [[Patrones arquitectónicos]]
- [[Patrones arquitectónicos III]] — los patrones de microservicios y resiliencia que no están en la lista de 13

## Preguntas de repaso

*Generadas por un agente a partir de esta nota.*

1. ¿Qué tienen en común los patrones de esta familia?
2. Elegí dos patrones de la familia que se confundan y explicá en qué se diferencian.
3. Para cada patrón de la familia, ¿qué pregunta de diseño responde?
