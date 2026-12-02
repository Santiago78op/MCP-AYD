---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software*, capítulo de patrones arquitectónicos (DTO · DAO · Polling · Webhook · Store and forward) Contraste: Martin Fowler — *Patterns of Enterprise Application Architecture*, Data Transfer Object · Hohpe y Woolf — *Enterprise Integration Patterns*, Guaranteed Delivery · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/17-patrones-arquitectonicos-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Webhook

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. Polling y Webhook corren sobre servidores HTTP de verdad.


> Invierte el modelo de consulta: en lugar de que los clientes pregunten constantemente por actualizaciones, es el proveedor quien notifica a los interesados cuando ocurre un evento.

*Fuente de la definición: Blancarte.*

**El problema.** Con cientos o miles de interesados haciendo Polling, las peticiones acumuladas "pueden llegar a colapsar al Provider". La analogía de Blancarte: el conductor de un bus escolar al que todos los chicos le preguntan a cada rato si ya llegaron.

**La solución.** Dos fases. **Registro**: el interesado indica qué eventos le importan y deja una **URL**. **Notificación**: cuando ocurre el evento, el Provider hace una petición HTTP a cada URL registrada.

## Cómo funciona

```mermaid
sequenceDiagram
    participant R as Requester
    participant P as Provider
    R->>P: registrar(evento, URL)
    P-->>R: 201 registrado
    Note over R,P: sin tráfico mientras no pasa nada
    Note over P: ocurre el evento
    P->>R: POST a la URL con el evento
    R-->>P: 200 recibido
```

| Participante | Rol |
|---|---|
| **Requester** | expone una URL y espera |
| **Provider** | guarda las suscripciones y avisa |

El código es la segunda mitad del ejemplo anterior. Con el mismo evento a los 300 ms: **1 aviso y 0 consultas** al Provider, contra 12 consultas del Polling.

| | Polling | Webhook |
|---|---|---|
| Quién inicia | el interesado | el proveedor |
| Tráfico sin novedades | constante | ninguno |
| Demora en enterarse | hasta un intervalo | casi inmediata |
| El interesado necesita | poder salir | **una URL accesible desde afuera** |
| Si el interesado está caído | consulta después | el aviso se pierde, salvo reintentos |

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Hay que avisar a varios sistemas de un evento | sin que consulten |
| Los eventos son esporádicos | el Polling sería casi todo desperdicio |
| Integraciones entre plataformas | pagos confirmados, *push* a un repositorio, mensajes entrantes |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| aviso casi instantáneo | el interesado debe exponer un punto de entrada público |
| descarga al Provider | hay que diseñar **reintentos**: si el receptor está caído, el aviso se pierde |
| escala con muchos suscriptores | el receptor debe **verificar** que el aviso es auténtico (firma) |
|  | los avisos pueden llegar repetidos o desordenados: el receptor debe ser idempotente |

## Por qué es arquitectónico y con qué se implementa

Igual que Polling, define la dirección de la comunicación entre sistemas; cambiar de uno a otro obliga a modificar **los dos lados**.

| Se implementa con | Dónde |
|---|---|
| **Observer** | es Observer a escala de sistemas: la lista de suscriptores son URL ([[Patrones de comportamiento I]]) |
| **Command** | el evento es un objeto serializado que describe qué pasó |
| **Store and forward** | para no perder avisos cuando el receptor no responde |

En desarrollo local el receptor no tiene URL pública: por eso existen los túneles. Para la interfaz, un webhook llega al **servidor**; hacer que el navegador se entere requiere otra pieza (eventos enviados por el servidor o WebSocket).

---

## Notas relacionadas

- [[Patrones arquitectónicos I]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Webhook y cómo funciona?
2. ¿Por qué Webhook es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Webhook y qué costo trae?
