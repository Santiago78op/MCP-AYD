---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software*, capítulo de patrones arquitectónicos (DTO · DAO · Polling · Webhook · Store and forward) Contraste: Martin Fowler — *Patterns of Enterprise Application Architecture*, Data Transfer Object · Hohpe y Woolf — *Enterprise Integration Patterns*, Guaranteed Delivery · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/17-patrones-arquitectonicos-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Polling

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. Polling y Webhook corren sobre servidores HTTP de verdad.


> Consiste en realizar consultas repetitivas y periódicas a un sistema externo para detectar cambios o nueva información.

*Fuente de la definición: Blancarte.*

**El problema.** Cuando algo pasa en un sistema externo "no tenemos forma de saberlo si no hasta que vamos al sistema y lo consultamos". A veces el otro no puede avisar: está detrás de un cortafuegos que solo permite conexiones salientes, o simplemente no ofrece un mecanismo de notificación.

**La solución.** El interesado (*Requestor*) le pregunta al proveedor (*Provider*) a intervalos fijos, sin detenerse, haya novedades o no.

## Cómo funciona

```mermaid
sequenceDiagram
    participant R as Requestor
    participant P as Provider
    loop cada N segundos
        R->>P: ¿hay novedades?
        P-->>R: no
    end
    Note over P: ocurre el evento
    R->>P: ¿hay novedades?
    P-->>R: sí
```

| Participante | Rol |
|---|---|
| **Requestor** | pregunta periódicamente |
| **Provider** | responde; no sabe quién lo consulta ni con qué frecuencia |

## Implementación

```typescript
import http from 'node:http'
const escuchar = (srv: http.Server) => new Promise<number>(r => srv.listen(0, () => r((srv.address() as { port: number }).port)))
const esperar = (ms: number) => new Promise(r => setTimeout(r, ms))

// Provider: un pedido que queda listo a los 300 ms
let listo = false, consultasRecibidas = 0
const suscriptores: string[] = []
const provider = http.createServer((req, res) => {
  if (req.url === '/estado') { consultasRecibidas++; res.end(JSON.stringify({ listo })) }
  else if (req.url === '/webhooks' && req.method === 'POST') {
    let cuerpo = ''; req.on('data', c => (cuerpo += c)); req.on('end', () => { suscriptores.push(JSON.parse(cuerpo).url); res.statusCode = 201; res.end() })
  } else { res.statusCode = 404; res.end() }
})
const puertoProvider = await escuchar(provider)
const base = `http://localhost:${puertoProvider}`
async function completarPedido() { listo = true; for (const url of suscriptores) await fetch(url, { method: 'POST', body: JSON.stringify({ evento: 'pedido.listo' }) }) }

// --- POLLING: el Requester pregunta cada 25 ms ---
let t0 = Date.now(); setTimeout(completarPedido, 300)
let preguntas = 0
while (true) { preguntas++; const r = await (await fetch(`${base}/estado`)).json() as { listo: boolean }; if (r.listo) break; await esperar(25) }
console.log(`polling: se enteró a los ~${Math.round((Date.now() - t0) / 50) * 50} ms; hizo ${preguntas} consultas y ${preguntas - 1} volvieron sin novedad`)

// --- WEBHOOK: el Requester deja su URL y espera ---
listo = false; consultasRecibidas = 0
let avisos = 0, tAviso = 0
const requester = http.createServer((req, res) => { req.resume(); req.on('end', () => { avisos++; tAviso = Date.now(); res.end() }) })
const puertoRequester = await escuchar(requester)
await fetch(`${base}/webhooks`, { method: 'POST', body: JSON.stringify({ url: `http://localhost:${puertoRequester}/aviso` }) })
t0 = Date.now(); setTimeout(completarPedido, 300)
await esperar(450)
console.log(`webhook: se enteró a los ~${Math.round((tAviso - t0) / 50) * 50} ms, con ${avisos} aviso y ${consultasRecibidas} consultas al provider`)
provider.close(); requester.close()
```

Salida:

```text
polling: se enteró a los ~300 ms; hizo 12 consultas y 11 volvieron sin novedad
webhook: se enteró a los ~300 ms, con 1 aviso y 0 consultas al provider
```

El pedido quedó listo a los 300 ms. Preguntando cada 25 ms, el Requestor hizo **12 consultas y 11 volvieron sin novedad**. La segunda línea es el mismo caso con Webhook, que se explica a continuación.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| El Provider está fuera de nuestro control y no ofrece notificaciones | es lo único posible |
| Hay un cortafuegos que impide conexiones entrantes | el interesado es quien inicia |
| Buscar archivos o registros nuevos | facturas por FTP, filas en una tabla |
| Monitorear estado y salud | procesos, infraestructura |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| funciona con cualquier sistema que se pueda consultar | desgasta el rendimiento del Provider |
| no exige que el Provider conozca al interesado | consumo constante aunque no pase nada |
| simple de implementar | **demora**: la novedad se ve recién en la consulta siguiente |
|  | con muchos interesados, la carga se multiplica |

## Por qué es arquitectónico y con qué se implementa

Fija **quién inicia la comunicación** y a qué ritmo: es una decisión sobre cómo se hablan dos componentes, y el Provider tiene que dimensionarse para ella.

El compromiso es el **intervalo**: corto, más carga y menos demora; largo, lo contrario. Variantes para suavizarlo: *long polling* (el servidor retiene la respuesta hasta tener algo) y espera creciente (*backoff*).

| Se implementa con | Dónde |
|---|---|
| **Iterator** | recorrer las novedades |
| **Template Method** | el ciclo fijo "consultar, comparar, procesar" |

Blancarte lo recomienda **como última alternativa**, y con control sobre los interesados para que no abusen. En una interfaz, es lo que hace un tablero que se refresca solo; en React conviene una librería de datos antes que un `setInterval` propio (*31-react-efectos-refs-y-hooks* (segundo cerebro)).

---

## Notas relacionadas

- [[Patrones arquitectónicos I]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Polling y cómo funciona?
2. ¿Por qué Polling es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Polling y qué costo trae?
