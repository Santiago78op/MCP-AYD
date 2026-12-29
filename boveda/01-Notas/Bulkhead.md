---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Michael Nygard — Release It!, 2.ª ed., capítulo Stability Patterns (Bulkheads, Circuit Breaker) · Microsoft — Azure Architecture Center, Bulkhead pattern. Ejemplo real: proyecto Tiquetera (Software Avanzado, USAC, diciembre de 2026), ADR-08'
fecha: 2026-12-28
alias: "bulkheads, mamparo, mamparos, patrón bulkhead, compartimientos, aislamiento de recursos"
---

# Bulkhead

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-12-28; las salidas son las reales. Es una simulación mínima en memoria: muestra el mecanismo, no es una implementación de producción.

> Repartir los recursos en **compartimientos** para que una falla agote solo el suyo y el resto siga funcionando.

El nombre viene de los **mamparos** de un barco: si se rompe el casco, se inunda una sección y el barco no se hunde. Nygard lo incluye entre sus patrones de estabilidad en *Release It!*

**El problema.** Un servicio **lento** es peor que uno caído. Cada llamada que espera retiene un hilo y una conexión. Si todos los destinos comparten el mismo grupo de hilos, un solo destino colgado se los queda todos y dejan de responder funciones que no tienen nada que ver.

**La solución.** Un cupo por destino. Cuando se llena, la siguiente llamada **a ese destino** falla rápido o toma otro camino.

## Cómo funciona

```mermaid
flowchart LR
    P["Peticiones"] --> S["Servicio"]
    S --> A["Cupo Pagos: 20<br/>lleno"]
    S --> B["Cupo Inventario: 50<br/>libre"]
    A --> PG["Pagos<br/>colgado"]
    B --> IN["Inventario<br/>responde"]
    A -. sin cupo .-> F["falla rápido o<br/>camino alterno"]
```

| Dónde se pone el mamparo | Ejemplo |
|---|---|
| **Semáforo** | máximo de llamadas simultáneas a un destino |
| **Grupo de hilos o de conexiones** | uno por destino |
| **Proceso o contenedor** | límites de CPU y memoria por servicio |
| **Instancias por cliente** | los clientes críticos tienen las suyas |

## Implementación

```typescript
class Mamparo {                                               // semáforo sin espera: si no hay cupo, falla rápido
  private libres: number
  constructor(cupo: number) { this.libres = cupo }
  entrar(): boolean { if (this.libres === 0) return false; this.libres--; return true }
}
// Pagos está colgado: quien entra no devuelve su hilo. El catálogo responde bien.
function simular(nombre: string, cupoPagos: number) {
  const hilos = new Mamparo(10), pagos = new Mamparo(cupoPagos)
  let colgados = 0, pendientes = 0, catalogo = 0
  for (let i = 0; i < 30; i++) {                              // llegan 30 cobros
    if (!pagos.entrar()) { pendientes++; continue }           // compartimiento lleno: se cobra después
    if (hilos.entrar()) colgados++; else pendientes++
  }
  for (let i = 0; i < 5; i++) if (hilos.entrar()) catalogo++  // y 5 consultas al catálogo
  console.log(`${nombre} hilos colgados=${colgados} cobros sin hilo=${pendientes} catálogo atendido=${catalogo}/5`)
}
simular('sin mamparo:    ', Infinity)
simular('mamparo de 4:   ', 4)
```

Salida:

```text
sin mamparo:     hilos colgados=10 cobros sin hilo=20 catálogo atendido=0/5
mamparo de 4:    hilos colgados=4 cobros sin hilo=26 catálogo atendido=5/5
```

Los cobros fallan en los dos casos: el mamparo **no arregla Pagos**. Lo que cambia es el catálogo, que pasa de 0 a 5 consultas atendidas.

## Bulkhead y Circuit Breaker

Son los dos patrones que más se confunden, y se usan juntos ([[Circuit Breaker]]).

| | Bulkhead | Circuit Breaker |
|---|---|---|
| Pregunta | ¿**cuánto** le doy a este destino? | ¿**sigo** llamando a este destino? |
| Mira | llamadas en curso ahora | fallas y lentitud recientes |
| Actúa | siempre, desde la primera llamada | cuando se supera el umbral |
| Protege | los recursos de **quien llama** | a quien llama y al destino, que puede recuperarse |
| Le falta | sigue insistiendo contra algo roto, hasta el cupo | mientras no se abre, no limita el daño |

El orden en el tiempo lo explica: el destino se cuelga, el **mamparo** contiene los primeros segundos y el **interruptor** se abre cuando junta evidencia.

## Cuándo usarlo y cuándo no

| Usarlo | No usarlo |
|---|---|
| se llama a varios destinos y uno puede ponerse lento | hay un solo destino y sin él no se puede hacer nada |
| hay funciones críticas y otras que no lo son | el sistema es chico y el cupo no se va a llenar |
| hay clientes que pueden acaparar el servicio | no se tolera tener capacidad reservada sin usar |

## Consecuencias

| Ventajas | Costos |
|---|---|
| la falla queda contenida | capacidad ociosa: el cupo libre de uno no lo usa otro |
| se puede dar prioridad a lo importante | hay que dimensionar cada cupo y revisarlo |
| el rechazo es rápido | exige decidir qué se responde cuando no hay cupo |

**Para dimensionar**, un punto de partida es la ley de Little: llamadas simultáneas ≈ llamadas por segundo × duración. Con 20 por segundo de 0,5 s hacen falta unas 10, más un margen.

## En la práctica: la Tiquetera

Valores del ADR-08; son decisiones de ese proyecto, no recomendaciones generales:

| Destino | Cupo | Si se llena |
|---|---|---|
| Pagos | 20 llamadas, sin espera | la orden queda `PENDIENTE_PAGO` y se cobra después por Kafka |
| Inventario | 50 llamadas, espera máxima de 50 ms | la llamada falla; el ADR no detalla una alternativa |

Pagos se comporta como un proveedor externo lento; por eso su cupo es menor. El sistema publica el cupo libre en la métrica `resilience4j_bulkhead_available_concurrent_calls`.

## Por qué es arquitectónico y con qué se relaciona

Atiende **un** aspecto (contener la falla), pero reparte los recursos de todo el servicio y define qué funciones sobreviven.

| Se relaciona con | Cómo |
|---|---|
| [[Circuit Breaker]] | la pareja habitual: uno limita, el otro corta |
| [[Contrapresión]] | el mamparo limita lo que **sale** hacia un destino; la contrapresión, lo que **entra** |
| [[Object Pool]] | un grupo de conexiones por destino es un mamparo |
| [[Proxy]] | el cupo se aplica envolviendo la llamada |
| [[Atributos de calidad]] | es una respuesta a un escenario de disponibilidad |

---

## Notas relacionadas

- [[Patrones arquitectónicos III]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Por qué un servicio lento hace más daño que uno caído?
2. ¿Qué diferencia hay entre Bulkhead y Circuit Breaker, y por qué se usan juntos?
3. En la simulación, ¿qué arregla el mamparo y qué no?
4. ¿Qué se paga por reservar un cupo a cada destino?
