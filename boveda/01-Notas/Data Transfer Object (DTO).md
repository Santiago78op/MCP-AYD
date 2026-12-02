---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software*, capítulo de patrones arquitectónicos (DTO · DAO · Polling · Webhook · Store and forward) Contraste: Martin Fowler — *Patterns of Enterprise Application Architecture*, Data Transfer Object · Hohpe y Woolf — *Enterprise Integration Patterns*, Guaranteed Delivery · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/17-patrones-arquitectonicos-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Data Transfer Object (DTO)

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. Polling y Webhook corren sobre servidores HTTP de verdad.


> Propone la creación de objetos planos con una serie de atributos que puedan ser enviados o recuperados del servidor en una sola invocación.

*Fuente de la definición: Blancarte. Fowler lo define como "un objeto que transporta datos entre procesos para reducir el número de llamadas".*

**El problema.** Devolver directamente las **entidades** (las clases que reflejan las tablas) tiene tres costos: viajan más datos de los necesarios, incluidos los que no deberían salir; hacen falta varias llamadas para juntar datos relacionados; y el cliente queda atado al modelo de datos, así que cambiar una tabla rompe a los consumidores.

**La solución.** Clases hechas **solo para transportar**: sin lógica, con exactamente los campos que el consumidor necesita, aunque vengan de varias tablas. Un **convertidor** (*assembler*) traduce entre entidad y DTO, y es el único lugar que conoce las dos formas.

## Cómo funciona

```mermaid
sequenceDiagram
    participant C as Cliente
    participant S as Servicio
    participant V as Convertidor
    participant BD as Base de datos
    C->>S: obtenerCliente(1)
    S->>BD: Cliente + Dirección
    BD-->>S: entidades
    S->>V: aClienteDTO(cliente, direccion)
    V-->>S: ClienteDTO
    S-->>C: ClienteDTO en una sola respuesta
```

| Participante | Rol |
|---|---|
| **Entidad** | refleja la tabla; no sale del servidor |
| **DTO** | objeto plano y serializable, sin lógica |
| **Convertidor** | traduce entre los dos |

## Implementación

```typescript
// Entidades: reflejan las tablas, incluido lo que no debe salir
interface Cliente { id: number; nombre: string; passwordHash: string; direccionId: number }
interface Direccion { id: number; calle: string; ciudad: string }
const clientes: Cliente[] = [{ id: 1, nombre: 'Ana', passwordHash: '$2b$10$secreto', direccionId: 7 }]
const direcciones: Direccion[] = [{ id: 7, calle: '6a avenida 1-20', ciudad: 'Guatemala' }]

// DTO: objeto plano, sin lógica, con exactamente lo que el cliente necesita
interface ClienteDTO { id: number; nombre: string; direccion: string }

// Convertidor (assembler): el único lugar que conoce las dos formas
function aClienteDTO(c: Cliente, d: Direccion): ClienteDTO {
  return { id: c.id, nombre: c.nombre, direccion: `${d.calle}, ${d.ciudad}` }
}
let llamadas = 0
function servicioObtenerCliente(id: number): ClienteDTO {       // una sola invocación remota
  llamadas++
  const c = clientes.find(x => x.id === id)!
  return aClienteDTO(c, direcciones.find(x => x.id === c.direccionId)!)
}
const dto = servicioObtenerCliente(1)
console.log(JSON.stringify(dto))
console.log('llamadas al servidor:', llamadas, '| ¿viaja el hash?', JSON.stringify(dto).includes('secreto'))
console.log('sin DTO viajaría:', JSON.stringify(clientes[0]))
```

Salida:

```text
{"id":1,"nombre":"Ana","direccion":"6a avenida 1-20, Guatemala"}
llamadas al servidor: 1 | ¿viaja el hash? false
sin DTO viajaría: {"id":1,"nombre":"Ana","passwordHash":"$2b$10$secreto","direccionId":7}
```

Una llamada devuelve datos de **dos** tablas, y el `passwordHash` no viaja. La última línea muestra lo que saldría devolviendo la entidad.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Servicios que intercambian datos con otros sistemas o con un frontend | la forma del mensaje es un contrato |
| Hay que juntar datos de varias fuentes en una respuesta | menos viajes de red |
| Se necesitan distintas "vistas" de los mismos datos | un DTO por vista |
| Hay campos que no deben salir | contraseñas, datos internos |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| el cliente no depende del modelo de datos interno | código de conversión que escribir y mantener |
| control total del formato, los nombres y los tipos | estructuras parecidas duplicadas |
| un cambio en la base no rompe a los consumidores |  |
| menos llamadas remotas |  |

## Por qué es arquitectónico y con qué se implementa

Define **el contrato** entre componentes: si cambia un DTO, cambian el servicio que lo emite y todos los clientes que lo consumen. Esa propagación es la marca del patrón arquitectónico.

| Se implementa con | Dónde |
|---|---|
| **Adapter** | el convertidor traduce una forma a otra ([[Patrones estructurales]]) |
| **Builder** | para armar DTO grandes |
| **Composite** | Blancarte señala que los convertidores se componen para armar otros más grandes |

En frontend es la misma regla: no dejar que la forma de una API se filtre a los componentes (*36-typescript-patrones-y-errores* (segundo cerebro) trata la validación de lo que llega). Fowler advierte sobre un nombre viejo: en Java se los llamó *value object*, que es otro patrón distinto.

---

## Notas relacionadas

- [[Patrones arquitectónicos I]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Data Transfer Object (DTO) y cómo funciona?
2. ¿Por qué Data Transfer Object (DTO) es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Data Transfer Object (DTO) y qué costo trae?
