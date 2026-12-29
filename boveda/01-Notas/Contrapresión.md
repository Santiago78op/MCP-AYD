---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — The Reactive Manifesto — glosario, Back-Pressure · Reactive Streams (reactive-streams.org) · Michael Nygard — Release It!, 2.ª ed., capítulo Stability Patterns (Shed Load, Create Back Pressure). Ejemplo real: proyecto Tiquetera (Software Avanzado, USAC, diciembre de 2026), ADR-08 y ADR-10'
fecha: 2026-12-28
alias: "contrapresion, backpressure, back-pressure, back pressure, contrapresión (backpressure), control de flujo, load shedding, rate limiting"
---

# Contrapresión

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-12-28; las salidas son las reales. Es una simulación mínima en memoria: muestra el mecanismo, no es una implementación de producción.

> *Backpressure*: cuando un componente no da abasto, **se lo hace saber a quien le manda trabajo** para que baje el ritmo.

**El problema.** Si llega más de lo que se procesa, la diferencia se acumula. Una cola sin límite no lo resuelve: lo esconde. Crece la memoria, crece la espera, y cuando se atiende una petición el cliente ya se fue.

**La solución.** Ponerle **límite** a cada cola y decidir qué pasa cuando se llena. El Manifiesto Reactivo lo plantea así: como el componente no puede con todo y tampoco puede caerse, tiene que comunicar que está bajo presión a los de arriba para que reduzcan la carga.

## Cómo funciona

```mermaid
flowchart LR
    C["Cliente"] -->|peticiones| E["Entrada<br/>límite por segundo"]
    E --> S["Servicio<br/>cupo en curso"]
    S --> B[("Base<br/>pool acotado")]
    B -. sin conexión .-> S
    S -. sin cupo .-> E
    E -. rechaza o frena .-> C
```

La señal viaja **al revés** que los datos, de la base hacia el cliente.

| Forma | Cómo | Cuándo |
|---|---|---|
| **Pedir por demanda** | el consumidor dice cuántos quiere (Reactive Streams) o los jala cuando puede (consumidor de Kafka) | el productor puede esperar |
| **Bloquear** | la cola llena detiene al productor | productor y consumidor en el mismo proceso |
| **Rechazar** | se responde "ocupado" de inmediato (HTTP 429 o 503) | el que llama es externo |

Rechazar se llama también **descarte de carga** (*load shedding*) y Nygard lo trata como patrón aparte: protege cuando no se puede frenar al que envía. Es contrapresión completa solo si el cliente **hace caso** y espera antes de reintentar.

## Implementación

```typescript
// Llegan 100 peticiones por segundo y el servicio procesa 60, durante 30 s
function simular(nombre: string, limite: number) {
  let cola = 0, rechazadas = 0, colaMaxima = 0
  for (let s = 0; s < 30; s++) {
    const cabe = Math.min(100, limite + 60 - cola)            // lo que sale este segundo también deja lugar
    rechazadas += 100 - cabe
    cola = Math.max(0, cola + cabe - 60)
    colaMaxima = Math.max(colaMaxima, cola)
  }
  console.log(`${nombre} cola máxima=${colaMaxima} espera del último=${(cola / 60).toFixed(1)} s rechazadas=${rechazadas}`)
}
simular('cola sin límite:', Infinity)
simular('cola de 30:     ', 30)
```

Salida:

```text
cola sin límite: cola máxima=1200 espera del último=20.0 s rechazadas=0
cola de 30:      cola máxima=30 espera del último=0.5 s rechazadas=1170
```

Los dos procesan 60 por segundo: la contrapresión **no da más capacidad**. Sin límite nadie recibe un rechazo, pero el último espera 20 segundos y empeora. Con límite se rechaza a muchos y el que entra espera medio segundo.

> [!warning] La trampa: agrandar la cola
> Una cola absorbe **picos**, no un exceso permanente. Si se recibe siempre más de lo que se procesa, una cola más grande solo retrasa el problema y agrega espera.

## Cuándo usarla y cuándo no

| Usarla | No usarla |
|---|---|
| la carga puede superar la capacidad | la carga es fija y conocida, muy por debajo del límite |
| el que envía puede esperar o reintentar después | no se puede perder ni demorar nada: primero hay que guardarlo ([[Store and forward]]) |
| hay un recurso escaso detrás, como la base | |

Va junto con el autoescalado, no en su lugar: escalar tarda, y la contrapresión protege **mientras tanto**.

## Consecuencias

| Ventajas | Costos |
|---|---|
| memoria y espera acotadas | hay usuarios que reciben un "no" |
| el sistema se degrada en vez de caerse | hay que elegir los límites y medirlos |
| el rechazo es información: dice que falta capacidad | si los clientes reintentan sin esperar, la carga aumenta |

Por eso el cliente reintenta con espera creciente y algo de azar (*backoff* con *jitter*).

## En la práctica: la Tiquetera

Límites para la venta flash, según el ADR-08:

| Dónde | Mecanismo | Valor |
|---|---|---|
| Entrada (Envoy) | cubeta de fichas por réplica | 800 por segundo, ráfaga de 1 500; el exceso recibe 429 |
| Inventario (Go) | semáforo de reservas en curso | 64 por pod, espera de 50 ms; sin cupo, `RESOURCE_EXHAUSTED` |
| Base de datos | tamaño del pool | 20 por pod × 6 pods = 120, menos que las 300 de `max_connections` |
| Consumidor de Pagos | un mensaje a la vez por consumidor | 3 consumidores, uno por partición |

- Los límites están **encadenados**: cada capa deja pasar lo que la siguiente aguanta.
- El ADR-10 no cuenta `RESOURCE_EXHAUSTED` como error al medir la latencia: es una respuesta correcta del sistema bajo carga.

## Por qué es arquitectónico y con qué se relaciona

Atiende **un** aspecto (la sobrecarga), pero solo funciona si **toda la cadena** respeta la señal: es un contrato entre componentes.

| Se relaciona con | Cómo |
|---|---|
| [[Bulkhead]] | reparte el cupo de salida por destino; la contrapresión acota la entrada |
| [[Circuit Breaker]] | reacciona a fallas; la contrapresión, al volumen. Un rechazo por carga no siempre debe contar como falla |
| [[API Gateway]] | buen lugar para el límite de entrada |
| [[Load Balance]] | reparte lo que se aceptó |
| [[Tuberías y filtros]] | un filtro lento necesita frenar al anterior |

---

## Notas relacionadas

- [[Patrones arquitectónicos III]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Por qué una cola sin límite esconde el problema en vez de resolverlo?
2. ¿En qué dirección viaja la señal de contrapresión?
3. ¿Qué diferencia hay entre frenar al productor y descartar carga?
4. ¿Por qué los reintentos sin espera anulan la contrapresión?
