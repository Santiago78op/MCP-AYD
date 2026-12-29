---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Circuit Breaker

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.


> Permite cortar la comunicación con un determinado servicio cuando se ha detectado que está fallando, evitando así que el sistema continúe fallando.

*Fuente de la definición: Blancarte. Lo popularizó Michael Nygard en *Release It!*; la descripción de los estados es de Martin Fowler.*

**El problema.** Una llamada remota puede fallar "o quedar colgada sin respuesta hasta que se cumple un tiempo límite". Si muchos insisten contra un servicio que no responde, se agotan los recursos de quien llama y la falla **se propaga en cascada**. Y seguir enviándole peticiones a un servidor saturado termina de hundirlo.

**La solución.** Envolver la llamada en un objeto que cuenta las fallas. Al superar un **umbral**, el circuito "se dispara y todas las llamadas siguientes devuelven un error **sin que la llamada protegida se haga**". Pasado un tiempo, deja pasar una llamada de prueba.

## Cómo funciona

```mermaid
stateDiagram-v2
    [*] --> CERRADO
    CERRADO --> ABIERTO : las fallas llegan al umbral
    ABIERTO --> MEDIO_ABIERTO : pasó el tiempo de espera
    MEDIO_ABIERTO --> CERRADO : la prueba funciona
    MEDIO_ABIERTO --> ABIERTO : la prueba falla
```

| Participante | Rol |
|---|---|
| **Cliente** | llama a través del interruptor |
| **Circuit Breaker** | cuenta fallas, decide si deja pasar, ofrece la respuesta alternativa |
| **Proveedor** | el servicio remoto que puede fallar |

## Implementación

```typescript
type Estado = 'CERRADO' | 'ABIERTO' | 'MEDIO_ABIERTO'
let ahora = 0                                          // reloj simulado, en segundos
class CircuitBreaker<T> {
  estado: Estado = 'CERRADO'; private fallos = 0; private abiertoDesde = 0
  private umbral: number; private espera: number; private llamar: () => T; private alterno: () => T
  constructor(llamar: () => T, alterno: () => T, umbral: number, espera: number) { this.llamar = llamar; this.alterno = alterno; this.umbral = umbral; this.espera = espera }
  ejecutar(): T {
    if (this.estado === 'ABIERTO') {
      if (ahora - this.abiertoDesde < this.espera) return this.alterno()          // falla rápido: ni intenta
      this.estado = 'MEDIO_ABIERTO'                                                // pasó la espera: una llamada de prueba
    }
    try {
      const r = this.llamar(); this.fallos = 0; this.estado = 'CERRADO'; return r
    } catch {
      this.fallos++
      if (this.estado === 'MEDIO_ABIERTO' || this.fallos >= this.umbral) { this.estado = 'ABIERTO'; this.abiertoDesde = ahora }
      return this.alterno()
    }
  }
}
let servicioSano = true, llamadasReales = 0
const pagos = () => { llamadasReales++; if (!servicioSano) throw new Error('timeout'); return 'cobro aprobado' }
const cb = new CircuitBreaker(pagos, () => 'cobro en cola (alterno)', 3, 30)
const paso = (nota: string) => console.log(`t=${String(ahora).padStart(2)} ${cb.ejecutar().padEnd(24)} estado=${cb.estado.padEnd(13)} llamadas reales=${llamadasReales}  ${nota}`)
paso('servicio sano')
servicioSano = false
paso('falla 1'); paso('falla 2'); paso('falla 3: se abre')
for (const t of [5, 10, 20]) { ahora = t; paso('bloqueada: no se llama al servicio') }
ahora = 31; paso('prueba: sigue caído, se reabre')
ahora = 50; paso('bloqueada')
servicioSano = true; ahora = 62; paso('prueba: se recuperó, se cierra')
paso('normal')
```

Salida:

```text
t= 0 cobro aprobado           estado=CERRADO       llamadas reales=1  servicio sano
t= 0 cobro en cola (alterno)  estado=CERRADO       llamadas reales=2  falla 1
t= 0 cobro en cola (alterno)  estado=CERRADO       llamadas reales=3  falla 2
t= 0 cobro en cola (alterno)  estado=ABIERTO       llamadas reales=4  falla 3: se abre
t= 5 cobro en cola (alterno)  estado=ABIERTO       llamadas reales=4  bloqueada: no se llama al servicio
t=10 cobro en cola (alterno)  estado=ABIERTO       llamadas reales=4  bloqueada: no se llama al servicio
t=20 cobro en cola (alterno)  estado=ABIERTO       llamadas reales=4  bloqueada: no se llama al servicio
t=31 cobro en cola (alterno)  estado=ABIERTO       llamadas reales=5  prueba: sigue caído, se reabre
t=50 cobro en cola (alterno)  estado=ABIERTO       llamadas reales=5  bloqueada
t=62 cobro aprobado           estado=CERRADO       llamadas reales=6  prueba: se recuperó, se cierra
t=62 cobro aprobado           estado=CERRADO       llamadas reales=7  normal
```

| Estado | Qué hace |
|---|---|
| **Cerrado** | lo normal: las llamadas pasan |
| **Abierto** | las llamadas se rechazan de inmediato, sin tocar al servicio |
| **Medio abierto** | pasa **una** llamada de prueba: si funciona, se cierra; si no, se reabre |

En la salida, mirar la columna de **llamadas reales**: después de la tercera falla queda en 4 durante tres peticiones seguidas. Esas no gastaron ni un tiempo de espera ni recursos del servicio caído. La prueba de `t=31` falla y reabre; la de `t=62` funciona y cierra.

El usuario siempre recibió una respuesta: "cobro en cola". Fowler lo plantea como la decisión clave: ¿se cancela la operación, o hay un camino alternativo?

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Llamadas a servicios remotos que pueden fallar o demorar | evita esperas inútiles |
| Procesos críticos que no pueden cancelarse | se ofrece un camino alternativo |
| Arquitecturas distribuidas | corta las fallas en cascada |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| falla rápido en vez de esperar un tiempo límite | hay que **calibrar** umbral y tiempos |
| le da aire al servicio caído para recuperarse | exige diseñar la respuesta alternativa |
| evita la cascada | un estado más que monitorear |
| el usuario recibe una respuesta degradada, no un error |  |

## Por qué es arquitectónico y con qué se implementa

Abarca **un** aspecto (qué pasa cuando un servicio remoto falla) pero cambiarlo altera el comportamiento de todos los que llaman a ese servicio. Es el ejemplo que usa la nota del curso para la trampa *alcance no es impacto* ([[Patrones arquitectónicos]]).

| Se implementa con | Dónde |
|---|---|
| **State** | sus tres estados son una máquina de estados; el código de arriba lo resuelve con una unión de literales ([[Patrones de comportamiento II]]) |
| **Proxy de protección** | se interpone con la misma interfaz que el servicio |
| **Null Object / Strategy** | la respuesta alternativa |

Fowler pide además **registrar** cada cambio de estado: un circuito que se abre es una señal de operación. La alternativa más común es encolar, es decir **Store and forward** ([[Patrones arquitectónicos I]]).

Para la interfaz es la diferencia entre "el botón no responde por 30 segundos" y "no pudimos confirmar tu pago, lo dejamos pendiente": heurísticas 1 y 9 (*01-heuristicas-de-nielsen* (segundo cerebro)).

---

## Notas relacionadas

- [[Patrones arquitectónicos II]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase
- [[Bulkhead]] — limita cuánto se gasta en un destino; su diferencia con este patrón está ahí
- [[Contrapresión]] — qué hacer con el exceso de carga

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Circuit Breaker y cómo funciona?
2. ¿Por qué Circuit Breaker es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Circuit Breaker y qué costo trae?
