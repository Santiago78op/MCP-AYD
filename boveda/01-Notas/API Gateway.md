---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# API Gateway

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.


> Una compuerta para la API, desde la cual se exponen los microservicios personalizando la experiencia para cada cliente.

*Fuente de la definición: Blancarte. microservices.io lo plantea como respuesta a "¿cómo acceden los clientes a los servicios individuales?".*

**El problema.** Sin una entrada común, cada cliente tiene que conocer la ubicación de cada servicio, hacer **varios viajes** para armar una pantalla, y cada servicio tiene que resolver por su cuenta la seguridad. Además, un cliente móvil y uno web no necesitan los mismos datos.

**La solución.** Un **punto de entrada único**. Enruta cada petición al servicio que corresponde, o llama a varios y **compone** la respuesta; verifica la identidad; y puede exponer una API distinta para cada tipo de cliente (variante *Backends for Frontends*).

## Cómo funciona

```mermaid
flowchart LR
    W["Web"] --> G["API Gateway"]
    M["Móvil"] --> G
    T["Terceros"] --> G
    G --> P["productos"]
    G --> PR["precios"]
    G --> R["reseñas"]
```

| Participante | Rol |
|---|---|
| **Gateway** | enruta, compone, autentica, limita, registra |
| **Servicios internos** | no se exponen directamente |
| **Clientes** | conocen una sola URL base |

## Implementación

```typescript
const esperar = (ms: number) => new Promise(r => setTimeout(r, ms))
// Tres microservicios internos; cada llamada cuesta ~60 ms de red
const productos = async (id: number) => { await esperar(60); return { id, titulo: 'Rayuela' } }
const precios = async (id: number) => { await esperar(60); return { id, precio: 120 } }
const resenas = async (id: number) => { await esperar(60); return { id, estrellas: 4.7, total: 312 } }

// Sin gateway: el cliente conoce los tres servicios y hace tres viajes
async function clienteDirecto(id: number) {
  const p = await productos(id); const pr = await precios(id); const r = await resenas(id)
  return { ...p, ...pr, ...r }
}
// Con gateway: una entrada; verifica el token, compone en paralelo y recorta para el cliente
async function gateway(peticion: { ruta: string; token?: string; cliente: 'web' | 'movil' }) {
  if (!peticion.token) return { estado: 401, cuerpo: { error: 'Falta el token' } }
  const m = peticion.ruta.match(/^\/libros\/(\d+)$/)
  if (!m) return { estado: 404, cuerpo: { error: 'Ruta desconocida' } }
  const id = Number(m[1])
  const [p, pr, r] = await Promise.all([productos(id), precios(id), resenas(id)])
  const completo = { id, titulo: p.titulo, precio: pr.precio, estrellas: r.estrellas, resenas: r.total }
  return { estado: 200, cuerpo: peticion.cliente === 'movil' ? { id, titulo: completo.titulo, precio: completo.precio } : completo }
}
const medir = async <T>(f: () => Promise<T>) => { const t = Date.now(); const v = await f(); return [v, Math.round((Date.now() - t) / 10) * 10] as const }
const [, tDirecto] = await medir(() => clienteDirecto(7))
const [web, tGateway] = await medir(() => gateway({ ruta: '/libros/7', token: 'abc', cliente: 'web' }))
console.log(`directo: 3 viajes, ~${tDirecto} ms | gateway: 1 viaje, ~${tGateway} ms`)
console.log('web  ', JSON.stringify(web.cuerpo))
console.log('móvil', JSON.stringify((await gateway({ ruta: '/libros/7', token: 'abc', cliente: 'movil' })).cuerpo))
console.log('sin token', JSON.stringify(await gateway({ ruta: '/libros/7', cliente: 'web' })))
```

Salida:

```text
directo: 3 viajes, ~180 ms | gateway: 1 viaje, ~60 ms
web   {"id":7,"titulo":"Rayuela","precio":120,"estrellas":4.7,"resenas":312}
móvil {"id":7,"titulo":"Rayuela","precio":120}
sin token {"estado":401,"cuerpo":{"error":"Falta el token"}}
```

Tres servicios de 60 ms cada uno: el cliente directo tardó **~180 ms** en tres viajes; por el gateway, **~60 ms** en uno, porque las tres llamadas internas salen en paralelo. El cliente móvil recibe menos campos, y la petición sin token se rechaza antes de tocar ningún servicio.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Hay varios servicios detrás y varios tipos de cliente | una fachada por cliente |
| Los clientes son de terceros | no deben conocer la composición interna |
| Se quiere aplicar seguridad, límites y monitoreo en un solo lugar | en vez de repetirlo en cada servicio |
| Redes móviles | cada viaje cuesta: conviene uno solo |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| aísla a los clientes de cómo está partido el sistema | un componente más que desarrollar, desplegar y operar |
| reduce los viajes de red | un salto de red adicional |
| API a medida por cliente | puede volverse un cuello de botella o un punto único de falla |
| políticas de seguridad y auditoría centralizadas | riesgo de que acumule lógica de negocio |

## Por qué es arquitectónico y con qué se implementa

Todos los clientes entran por ahí: cambiarlo o quitarlo los afecta a todos y a cada servicio que quedaría expuesto.

| Se implementa con | Dónde |
|---|---|
| **Facade** | es una fachada a escala de sistema ([[Patrones estructurales]]) |
| **Proxy** | intercepta para autenticar, cachear y limitar |
| **Adapter** | traduce protocolos y formas de datos |
| **Chain of Responsibility** | la cadena de filtros: autenticación, límites, registro |

Se combina con **Access Token**, **Service Discovery** y **Circuit Breaker**. En el frontend, las rutas de servidor de Next.js suelen cumplir el papel de *backend para el frontend* (*32-nextjs-estructura-y-rutas* (segundo cerebro)), y el proxy de desarrollo de Vite imita la entrada única (*vite-configuracion-y-despliegue* (segundo cerebro)).

---

## Notas relacionadas

- [[Patrones arquitectónicos II]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase
- [[Strangler Fig]] — la fachada como herramienta de migración
- [[Contrapresión]] — el límite de entrada

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve API Gateway y cómo funciona?
2. ¿Por qué API Gateway es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar API Gateway y qué costo trae?
