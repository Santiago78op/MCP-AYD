---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Load Balance

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.


> Distribuye la carga de trabajo entre múltiples servidores, lo que permite que las aplicaciones escalen horizontalmente.

*Fuente de la definición: Blancarte.*

**El problema.** "El principal problema que tienen las aplicaciones de hoy en día son las limitaciones del hardware": un solo servidor, por potente que sea, tiene un tope, y además es un punto único de falla.

**La solución.** Poner varios servidores idénticos y, delante, un **balanceador** que reparte las peticiones. Los clientes conocen una sola dirección.

## Cómo funciona

```mermaid
flowchart LR
    C1["Cliente"] --> LB["Balanceador"]
    C2["Cliente"] --> LB
    LB --> S1["srv1"]
    LB --> S2["srv2"]
    LB -. fuera de rotación .-x S3["srv3 caído"]
```

| Participante | Rol |
|---|---|
| **Balanceador** | recibe todo y elige a quién derivar |
| **Instancias** | copias idénticas de la aplicación |
| **Chequeo de salud** | saca de la rotación a las que no responden |

## Implementación

```typescript
interface Servidor { nombre: string; peso: number; activas: number; sano: boolean }
const crear = (): Servidor[] => [{ nombre: 'srv1', peso: 3, activas: 0, sano: true }, { nombre: 'srv2', peso: 1, activas: 0, sano: true }, { nombre: 'srv3', peso: 1, activas: 0, sano: true }]
type Algoritmo = (sanos: Servidor[]) => Servidor
function roundRobin(): Algoritmo { let i = 0; return s => s[i++ % s.length] }
function ponderado(): Algoritmo { let i = 0; return s => { const fila = s.flatMap(x => Array<Servidor>(x.peso).fill(x)); return fila[i++ % fila.length] } }
const menosConexiones: Algoritmo = s => s.reduce((a, b) => (b.activas < a.activas ? b : a))

function repartir(servidores: Servidor[], elegir: Algoritmo, n: number) {
  const cuenta: Record<string, number> = {}
  for (let k = 0; k < n; k++) {
    const sanos = servidores.filter(s => s.sano)          // el chequeo de salud saca a los caídos
    const s = elegir(sanos); cuenta[s.nombre] = (cuenta[s.nombre] ?? 0) + 1
  }
  return cuenta
}
console.log('round robin   ', repartir(crear(), roundRobin(), 12))
console.log('ponderado 3-1-1', repartir(crear(), ponderado(), 10))
const caido = crear(); caido[1].sano = false
console.log('srv2 caído    ', repartir(caido, roundRobin(), 12))
const ocupados = crear(); ocupados[0].activas = 8; ocupados[1].activas = 2; ocupados[2].activas = 5
console.log('menos conexiones elige:', menosConexiones(ocupados).nombre)
```

Salida:

```text
round robin    { srv1: 4, srv2: 4, srv3: 4 }
ponderado 3-1-1 { srv1: 6, srv2: 2, srv3: 2 }
srv2 caído     { srv1: 6, srv3: 6 }
menos conexiones elige: srv2
```

| Escalar | Cómo | Límite |
|---|---|---|
| **Vertical** | más procesador, memoria o disco en el mismo servidor | físico, y sigue siendo un punto único de falla |
| **Horizontal** | más servidores | teóricamente ninguno; exige balanceador |

Los algoritmos del ejemplo son los de nginx:

| Algoritmo | Cómo elige | Cuándo |
|---|---|---|
| **Round robin** | por turno; es el valor por defecto | instancias iguales, peticiones parecidas |
| **Ponderado** | por turno, respetando pesos: con 3-1-1, de cada 5 peticiones 3 van al primero | instancias de distinta capacidad |
| **Menos conexiones** | a la que tiene menos conexiones activas | peticiones de duración muy dispar |
| **Hash de IP** | la misma IP siempre al mismo servidor | sesiones pegadas a un servidor |

Con `srv2` caído, sus peticiones se reparten solas entre los otros dos.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| La disponibilidad es fundamental | una instancia caída no tira el servicio |
| Un servidor no alcanza | escalamiento horizontal |
| Se quiere desplegar sin corte | se rota instancia por instancia |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| escala agregando instancias | el balanceador mismo puede ser un punto único de falla: se duplica |
| tolera la caída de instancias | la aplicación debe ser **sin estado**, o compartir la sesión |
| despliegues sin interrupción | un componente más que operar |

## Por qué es arquitectónico y con qué se implementa

Decide **cómo llega cada petición a la aplicación**, y obliga a que la aplicación no guarde estado en memoria: una restricción que atraviesa todo el diseño. Por eso con round robin "no hay garantía de que el mismo cliente llegue siempre al mismo servidor" (nginx), y la sesión va a un almacén compartido o a un token.

| Se implementa con | Dónde |
|---|---|
| **Strategy** | cada algoritmo de balanceo es una estrategia intercambiable ([[Patrones de comportamiento I]]) |
| **Proxy** | el balanceador se interpone con la misma interfaz que el servicio ([[Patrones estructurales]]) |

En la nube es un servicio administrado; en AYD2 aparece en los ejemplos de despliegue en varios niveles y en varias zonas ([[Arquitectura en la nube]]).

---

## Notas relacionadas

- [[Patrones arquitectónicos II]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Load Balance y cómo funciona?
2. ¿Por qué Load Balance es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Load Balance y qué costo trae?
