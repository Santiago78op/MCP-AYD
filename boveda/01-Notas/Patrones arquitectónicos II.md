---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Patrones arquitectónicos II

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* ([Load Balancer](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/load-balancer) · [Service Registry](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/service-registry) · [Service Discovery](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/service-discovery) · [API Gateway](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/api-gateway) · [Access Token](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/access-token) · [Single Sign On](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/sso) · [Circuit Breaker](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/circuit-breaker) · [Log aggregation](https://reactiveprogramming.io/blog/es/patrones-arquitectonicos/log-aggregation))
> Contraste: Chris Richardson — microservices.io ([API Gateway](https://microservices.io/patterns/apigateway.html) · [Service Registry](https://microservices.io/patterns/service-registry.html) · [Client-side discovery](https://microservices.io/patterns/client-side-discovery.html) · [Access Token](https://microservices.io/patterns/security/access-token.html) · [Log aggregation](https://microservices.io/patterns/observability/application-logging.html)) · Martin Fowler — [Circuit Breaker](https://martinfowler.com/bliki/CircuitBreaker.html) · [nginx — load balancing](https://nginx.org/en/docs/http/load_balancing.html) · [RFC 7519 — JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519) · [OpenID Connect](https://openid.net/developers/how-connect-works/) · apuntes de AYD2 (USAC)
> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.

## Qué cubre

Los ocho patrones arquitectónicos restantes de la lista de 13 del curso; los cinco de integración están en [[Patrones arquitectónicos I]].

| # | Patrón | Pregunta que responde | Atributo de calidad |
|---|---|---|---|
| 5 | **Load Balance** | ¿cómo reparto la carga entre varias instancias? | escalabilidad, disponibilidad |
| 6 | **Service Registry** | ¿dónde está cada servicio ahora mismo? | escalabilidad |
| 7 | **Service Discovery** | ¿cómo encuentra un cliente a un servicio? | escalabilidad |
| 8 | **API Gateway** | ¿por dónde entran los clientes? | seguridad, rendimiento |
| 9 | **Access Token** | ¿cómo demuestro quién soy en cada petición? | seguridad |
| 10 | **Single Sign On** | ¿cómo entro a varias aplicaciones con un solo inicio de sesión? | seguridad, usabilidad |
| 12 | **Circuit Breaker** | ¿cómo evito que una falla se propague? | disponibilidad |
| 13 | **Log aggregation** | ¿cómo sigo una petición entre muchos servicios? | observabilidad |

Casi todos aparecen cuando el sistema pasa de un proceso a **varios**: son las piezas con las que se arma una arquitectura de servicios ([[Arquitectura en capas]], [[Arquitectura en la nube]]). La columna de atributos de calidad los conecta con los drivers ([[Drivers arquitectónicos]]): cada uno es la respuesta a un escenario de calidad concreto.

---


## Cómo encajan entre sí

```mermaid
flowchart LR
    C["Cliente"] -->|token| GW["API Gateway"]
    IDP["Proveedor de identidad<br/>SSO"] -. emite token .-> C
    GW -->|consulta| SR["Service Registry"]
    GW --> CB["Circuit Breaker"]
    CB --> LB["Load Balance"]
    LB --> S1["instancia 1"]
    LB --> S2["instancia 2"]
    S1 -. se registra .-> SR
    S2 -. se registra .-> SR
    S1 --> Q["Cola<br/>Store and forward"]
    S1 -. registros .-> LA["Log aggregation"]
    S2 -. registros .-> LA
    GW -. registros .-> LA
```

Una petición típica: el usuario se autentica una vez (**SSO**) y recibe un **Access Token**; entra por el **API Gateway**, que verifica el token y averigua dónde está el servicio (**Service Registry** y **Discovery**); la llamada pasa por un **Circuit Breaker** y un **Load Balance** hasta una instancia, que responde con un **DTO** leído a través de un **DAO**, deja un mensaje en una cola (**Store and forward**) y registra lo ocurrido en el **agregador**.

## Cómo distinguirlos

| Se confunden | La diferencia |
|---|---|
| **Service Registry y Service Discovery** | el registro **es** el catálogo; el descubrimiento es **consultarlo** para elegir una instancia |
| **Load Balance y API Gateway** | el balanceador reparte entre copias **del mismo** servicio; el gateway enruta hacia servicios **distintos** |
| **API Gateway y Facade** | la misma idea a dos escalas: sistema y clases |
| **Access Token y SSO** | el token es la credencial; SSO es el esquema que centraliza quién la emite |
| **Circuit Breaker y reintento** | reintentar insiste; el interruptor **deja de insistir** |
| **Circuit Breaker y Load Balance** | el balanceador saca instancias caídas; el interruptor protege a quien llama cuando el servicio entero falla |

## De los drivers a los patrones

| Escenario de calidad | Patrón |
|---|---|
| "soportar 10 000 peticiones simultáneas" | Load Balance + Service Discovery |
| "99,99 % de disponibilidad" | Load Balance + Circuit Breaker |
| "no perder transacciones ante una caída de red" | Store and forward |
| "datos sensibles protegidos, sesión sin estado" | Access Token |
| "un solo inicio de sesión para todos los sistemas" | SSO |
| "diagnosticar un error en menos de una hora" | Log aggregation |
| "los clientes móviles cargan con una sola petición" | API Gateway |

Es el recorrido de [[Drivers arquitectónicos]]: cada patrón entra al diseño porque un escenario lo pide, y cada uno canjea un atributo por otro (casi siempre, complejidad de operación).

---

## Patrones de esta familia

- [[Load Balance]]
- [[Service Registry]]
- [[Service Discovery]]
- [[API Gateway]]
- [[Access Token]]
- [[Single Sign On (SSO)]]
- [[Circuit Breaker]]
- [[Log aggregation]]

## Notas relacionadas

- [[Patrones arquitectónicos]]
- [[Patrones arquitectónicos III]] — los patrones de microservicios y resiliencia que no están en la lista de 13

## Preguntas de repaso

*Generadas por un agente a partir de esta nota.*

1. ¿Qué tienen en común los patrones de esta familia?
2. Elegí dos patrones de la familia que se confundan y explicá en qué se diferencian.
3. Para cada patrón de la familia, ¿qué pregunta de diseño responde?
