---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — James Lewis y Martin Fowler — Microservices (25 de marzo de 2014) · Martin Fowler — MonolithFirst (2015) · Chris Richardson — microservices.io (Microservice architecture · Database per service) · Bass, Clements y Kazman — Software Architecture in Practice, 4.ª ed., citado en Estilos arquitectónicos §8. Ejemplo real: proyecto Tiquetera (Software Avanzado, USAC, diciembre de 2026), ADR-01, ADR-04, ADR-06, ADR-07 y ADR-08'
fecha: 2026-12-28
alias: "microservicios, microservicio, microservices, arquitectura de microservicio, base de datos por servicio, database per service"
---

# Arquitectura de microservicios

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. La clase solo **nombró** este estilo (el 6 de su lista de nueve): para el examen manda [[Estilos arquitectónicos]].

> Una **sola aplicación** construida como un conjunto de servicios pequeños, cada uno en su propio proceso, organizados por **capacidad de negocio** y **desplegables por separado**.

*Definición resumida de Lewis y Fowler (2014). Ellos mismos aclaran que no hay una definición precisa del estilo, sino características comunes.*

**El problema.** En un monolito grande, un cambio chico obliga a desplegar todo, hay que escalar todo aunque solo una parte tenga carga, y muchos equipos se estorban en el mismo código ([[Arquitectura monolítica]]).

**La solución.** Partir por capacidades de negocio. Cada servicio tiene su código, sus datos y su despliegue, y se comunica solo por la red.

## Cómo se ve

```mermaid
flowchart LR
    C["Clientes"] --> G["API Gateway"]
    G --> O["Órdenes"]
    G --> I["Inventario"]
    G --> P["Pagos"]
    O --> BO[("base Órdenes")]
    I --> BI[("base Inventario")]
    P --> BP[("base Pagos")]
    O -->|eventos| B["Bus de eventos"]
    I -->|eventos| B
    P -->|eventos| B
```

**Como estilo**, en términos de componentes y conectores:

| | |
|---|---|
| **Componentes** | servicios que se despliegan de forma independiente |
| **Conectores** | llamadas remotas (HTTP, gRPC) y mensajes |
| **Restricciones** | nadie lee la base de otro; toda comunicación pasa por el contrato publicado |
| **Favorece** | despliegue independiente, escalar por partes, autonomía de equipos, aislar fallas |
| **Sacrifica** | simplicidad de operación, consistencia inmediata, latencia, facilidad para depurar |

> [!warning] La trampa: el monolito distribuido
> Si para cambiar un servicio hay que desplegar otros al mismo tiempo, o si comparten tablas, se tiene el costo de la red **sin** la independencia. La prueba: *¿puedo desplegar este servicio solo, hoy?*

## Microservicios, SOA y monolito modular

| | Monolito modular | SOA | Microservicios |
|---|---|---|---|
| Alcance | una aplicación | varias aplicaciones, incluso de organizaciones distintas | una aplicación de una organización |
| Despliegue | uno solo | por servicio | por servicio |
| Datos | una base, esquemas separados | depende: cada aplicación trae la suya | una base por servicio |
| Integración | llamadas en proceso | a menudo un bus (ESB) con lógica | canales simples; la lógica está en los servicios |

La distinción de alcance es del SAIP ([[Estilos arquitectónicos]] §8); la del bus, de Lewis y Fowler, que hablan de *extremos inteligentes y tuberías tontas*. En la lista de la clase **SOA y microservicios son estilos distintos** (5 y 6) → [[Arquitectura orientada a servicios]].

## Los problemas que trae y el patrón que responde a cada uno

| Aparece porque hay red y bases separadas | Patrón |
|---|---|
| no hay transacción entre servicios | [[Saga]] |
| guardar y avisar no es atómico | [[Transactional Outbox]] |
| no se puede hacer `JOIN` entre servicios | [[CQRS]] |
| un servicio lento arrastra a los demás | [[Circuit Breaker]] · [[Bulkhead]] |
| llega más carga de la que se soporta | [[Contrapresión]] |
| ¿dónde está cada servicio? | [[Service Registry]] · [[Service Discovery]] |
| ¿por dónde entran los clientes? | [[API Gateway]] |
| una petición cruza muchos registros | [[Log aggregation]] |
| ¿cómo se llega desde un monolito? | [[Strangler Fig]] |

La tabla también se lee al revés: es el **precio** del estilo.

## Cuándo usarlos y cuándo no

| Usarlos | No usarlos |
|---|---|
| varios equipos necesitan desplegar sin coordinarse | un equipo chico: el costo de operar supera la ventaja |
| las partes tienen cargas o necesidades muy distintas | el dominio es nuevo y los límites todavía se mueven |
| hay despliegue automático y monitoreo | no hay automatización: cada servicio multiplica el trabajo manual |

Fowler recomienda **empezar con un monolito**: es difícil acertar los límites al principio, y mover algo entre servicios cuesta mucho más que moverlo dentro de un monolito.

**Para cortar:** por capacidad de negocio (Inventario, Pagos), no por capa técnica (servicio de pantallas, servicio de base de datos).

## Consecuencias

| Ventajas | Costos |
|---|---|
| un cambio se despliega sin tocar el resto | todo lo remoto puede fallar o tardar |
| se escala solo lo que lo necesita | consistencia eventual entre servicios |
| cada servicio elige su tecnología | varias tecnologías que alguien tiene que saber mantener |
| la falla puede quedar contenida, **si se diseña para eso** | contratos que versionar, pruebas de integración y trazas distribuidas |

## En la práctica: la Tiquetera

Sirve de ejemplo porque **no** partió todo:

| Fase | Arquitectura | Razón |
|---|---|---|
| 1 | monolito modular con cinco módulos | un solo despliegue, con límites ya marcados (ADR-01) |
| 2 | monolito + Inventario (Go) + Pagos (.NET) | Inventario recibe las ráfagas; Pagos depende de un proveedor externo (ADR-06) |

- Catálogo, Órdenes y Notificaciones **se quedaron** en el monolito: Catálogo casi no cambia y Órdenes orquesta la saga.
- **Base por servicio con una salvedad declarada:** cada uno tiene su base y su usuario, pero en la misma instancia de PostgreSQL. Lo que se separa es quién puede leer y escribir. El costo escrito en el ADR-07 es que esa instancia es un punto único de falla.
- **Lo que costó:** tres lenguajes en el pipeline (ADR-06), y límites de tiempo, reintentos, circuit breaker y bulkhead en las llamadas que antes eran en proceso (ADR-08).

## Con qué se relaciona

Es un **estilo**, no un patrón: organiza el sistema entero. La captura de clase tiene un archivo llamado *9-Microservicios-Patron*, pero la diapositiva dice estilo.

---

## Notas relacionadas

- [[Estilos arquitectónicos]] — la lista de nueve de la clase y la distinción del SAIP
- [[Arquitectura orientada a servicios]] — el estilo que la clase sí desarrolló
- [[Arquitectura monolítica]] — el punto de comparación
- [[Arquitectura hexagonal]] — una forma de organizar cada servicio por dentro
- [[Arquitectura en la nube]] — donde suelen desplegarse
- [[Patrones arquitectónicos III]] — los patrones que la acompañan

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué hace que un conjunto de servicios sea un monolito distribuido?
2. ¿En qué se diferencian microservicios y SOA?
3. Nombrá tres problemas que trae la base por servicio y el patrón que responde a cada uno.
4. ¿Por qué Fowler recomienda empezar con un monolito?
5. ¿Por qué la Tiquetera no extrajo todos sus módulos?
