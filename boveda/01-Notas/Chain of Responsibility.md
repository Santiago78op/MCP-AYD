---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (una página por patrón: Iterator, Command, Observer, Template Method, Strategy, Chain of Responsibility) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/15-patrones-de-comportamiento-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Chain of Responsibility

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: cadena de responsabilidad.*

> Permite pasar solicitudes a lo largo de una cadena de manejadores. Al recibir una solicitud, cada manejador decide si la procesa o si la pasa al siguiente manejador de la cadena.

**El problema.** Un sistema de pedidos que necesita comprobar autenticación, validar datos, frenar fuerza bruta y consultar una caché, en ese orden. Todo en un solo método queda inmanejable y no se puede reutilizar una comprobación en otro lado.

**La solución.** Cada comprobación es un **manejador** con un único método y una referencia al siguiente. Hay dos variantes: cada manejador procesa y **decide si pasa** la solicitud, o **solo uno** la procesa y los demás la dejan pasar.

## Estructura

```mermaid
classDiagram
    class Manejador {
      <<abstract>>
      -siguiente Manejador
      +enlazar(m)
      +manejar(p)
    }
    Manejador <|-- Autenticacion
    Manejador <|-- Validacion
    Manejador <|-- Existencias
    Manejador o--> Manejador : siguiente
    Cliente ..> Manejador
```

| Participante | Rol |
|---|---|
| **Manejadora** | interfaz: manejar, y fijar al siguiente |
| **Manejadora base** (opcional) | guarda la referencia y pasa la solicitud por defecto |
| **Manejadores concretos** | deciden si procesan y si pasan |
| **Cliente** | arma la cadena y le entrega la solicitud |

## Implementación

```typescript
interface Pedido { usuario: string | null; cantidad: number; stock: number }
abstract class Manejador {
  private siguiente: Manejador | null = null
  enlazar(m: Manejador) { this.siguiente = m; return m }
  manejar(p: Pedido): string { return this.siguiente ? this.siguiente.manejar(p) : 'pedido aceptado' }
}
class Autenticacion extends Manejador { manejar(p: Pedido) { return p.usuario ? super.manejar(p) : 'rechazado: hay que iniciar sesión' } }
class Validacion extends Manejador { manejar(p: Pedido) { return p.cantidad > 0 ? super.manejar(p) : 'rechazado: cantidad inválida' } }
class Existencias extends Manejador { manejar(p: Pedido) { return p.cantidad <= p.stock ? super.manejar(p) : 'rechazado: sin existencias' } }

const cadena = new Autenticacion(); cadena.enlazar(new Validacion()).enlazar(new Existencias())
console.log(cadena.manejar({ usuario: 'ana', cantidad: 2, stock: 5 }))
console.log(cadena.manejar({ usuario: null, cantidad: 2, stock: 5 }))
console.log(cadena.manejar({ usuario: 'ana', cantidad: 0, stock: 5 }))
console.log(cadena.manejar({ usuario: 'ana', cantidad: 9, stock: 5 }))

// La forma habitual en web: una cadena de middlewares
type Middleware = (peticion: string[], siguiente: () => void) => void
const correr = (ms: Middleware[], peticion: string[]) => { const paso = (i: number) => { if (i < ms.length) ms[i](peticion, () => paso(i + 1)) }; paso(0); return peticion }
console.log(correr([(p, s) => { p.push('log'); s() }, (p, s) => { p.push('auth'); s() }, p => { p.push('respuesta') }], []))
```

Salida:

```text
pedido aceptado
rechazado: hay que iniciar sesión
rechazado: cantidad inválida
rechazado: sin existencias
[ 'log', 'auth', 'respuesta' ]
```

Cada rechazo viene del **primer** manejador que falla; los siguientes ni se ejecutan. La segunda parte es la forma más común en web: una cadena de **middlewares**, donde cada uno llama a `siguiente()` o corta.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Hay que procesar distintos tipos de solicitudes sin conocer de antemano los tipos ni el orden | cada manejador decide |
| Es esencial ejecutar varios manejadores en un orden específico | el orden es el de la cadena |
| El conjunto de manejadores y su orden cambian en ejecución | la cadena se reconfigura |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| se controla el orden de procesamiento | una solicitud puede quedar **sin procesar** |
| separa a quien invoca de quienes procesan |  |
| manejadores nuevos sin tocar el código existente |  |

## Relación con otros patrones

- Una de las cuatro formas de conectar emisores y receptores, junto con **Command**, **Mediator** y **Observer**.
- Con **Composite**: una hoja pasa la solicitud a su padre, y así hasta la raíz.
- Los manejadores pueden ser **Command**.
- **Decorator** se construye parecido, pero no puede cortar el flujo.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| El DOM | la **propagación de eventos**: el clic sube de hijo a padre hasta que alguien llama `stopPropagation()` |
| Servidores | middlewares de Express; el `proxy.ts` de Next.js (*32-nextjs-estructura-y-rutas* (segundo cerebro)) |
| Validación | reglas que se aplican en orden y cortan en la primera que falla |
| React | los límites de error: el error sube hasta el `error.tsx` más cercano |

---

## Notas relacionadas

- [[Patrones de comportamiento I]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Chain of Responsibility y cuál es su idea central?
2. ¿Cuándo conviene usar Chain of Responsibility y cuándo no?
3. ¿Qué costo o desventaja trae Chain of Responsibility?
4. ¿Con qué otro patrón se relaciona o se confunde Chain of Responsibility, y en qué se diferencian?
