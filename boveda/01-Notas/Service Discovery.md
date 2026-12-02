---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Service Discovery

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.


> Complemento del Service Registry: recupera del registro las instancias disponibles de un servicio y balancea la carga entre ellas, para que las aplicaciones localicen los servicios sin configuraciones estáticas.

*Fuente de la definición: Blancarte.*

**El problema.** En la nube hay **elasticidad**: las instancias aparecen con IP aleatorias y desaparecen. Un archivo de configuración con direcciones fijas queda obsoleto enseguida y exige intervención humana.

**La solución.** Quien necesita llamar a un servicio le pregunta al registro qué instancias están vivas, y elige una. Hay dos variantes según **quién** pregunta.

## Cómo funciona

```mermaid
flowchart TB
    subgraph LC["Del lado del cliente"]
        A1["Cliente"] -->|1. ¿instancias de pagos?| R1["Registro"]
        A1 -->|2. elige y llama| P1["pagos"]
    end
    subgraph LS["Del lado del servidor"]
        A2["Cliente"] -->|1. llama a una URL fija| LB["Balanceador"]
        LB -->|2. consulta| R2["Registro"]
        LB -->|3. deriva| P2["pagos"]
    end
```

El ejemplo de la sección anterior es descubrimiento **del lado del cliente**: `ClienteConDescubrimiento` consulta el registro y reparte por turnos.

| | Del lado del cliente | Del lado del servidor |
|---|---|---|
| Quién consulta el registro | el cliente | un balanceador o enrutador |
| El cliente conoce | el registro | una sola URL |
| Algoritmo de balanceo | lo elige el cliente | lo fija el balanceador |
| Saltos de red | menos | uno más |
| Costo | la lógica de descubrimiento hay que implementarla **en cada lenguaje** | un componente más que administrar |
| Sin el registro | puede seguir un tiempo con su caché | depende del balanceador |

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Microservicios y aplicaciones nativas de la nube | instancias dinámicas |
| Entornos con escalado automático | nadie edita configuración a mano |
| Se necesita alta disponibilidad | las instancias caídas dejan de recibir tráfico |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| sin direcciones fijas en la configuración | acopla al cliente con el registro (variante cliente) |
| las instancias nuevas reciben tráfico solas | o agrega un intermediario (variante servidor) |
| las caídas salen de rotación |  |

## Por qué es arquitectónico y con qué se implementa

Determina cómo se **localizan** los componentes entre sí: cambiar de una variante a la otra toca a todos los clientes.

| Se implementa con | Dónde |
|---|---|
| **Proxy** | el cliente llama a un nombre lógico y el proxy resuelve la instancia |
| **Strategy** | el algoritmo de balanceo |
| **Service Registry + Load Balance** | Service Discovery es la combinación de los dos |

---

## Notas relacionadas

- [[Patrones arquitectónicos II]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Service Discovery y cómo funciona?
2. ¿Por qué Service Discovery es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Service Discovery y qué costo trae?
