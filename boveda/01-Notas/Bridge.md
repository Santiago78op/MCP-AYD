---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones estructurales (una página por patrón: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/14-patrones-estructurales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Bridge

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: puente.*

> Permite dividir una clase grande, o un grupo de clases estrechamente relacionadas, en dos jerarquías separadas (abstracción e implementación) que pueden desarrollarse independientemente la una de la otra.

**El problema.** Una clase `Forma` con subclases `Circulo` y `Cuadrado`, a la que se le suma el color: `CirculoRojo`, `CirculoAzul`, `CuadradoRojo`… Cada dimensión nueva **multiplica** las subclases.

**La solución.** Pasar de herencia a composición: sacar una de las dimensiones a su propia jerarquía y hacer que la primera guarde una **referencia** a ella. *Abstracción* es la capa de control de alto nivel; *implementación* es la que hace el trabajo concreto.

## Estructura

```mermaid
classDiagram
    class Aviso {
      #canal Canal
      +notificar(m)
      +cambiarCanal(c)
    }
    class AvisoUrgente {
      +notificar(m)
    }
    class Canal {
      <<interface>>
      +enviar(texto)
    }
    Aviso <|-- AvisoUrgente
    Aviso o--> Canal : puente
    Canal <|.. Correo
    Canal <|.. Sms
```

| Participante | Rol |
|---|---|
| **Abstracción** (`Aviso`) | lógica de alto nivel; delega en la implementación |
| **Abstracción refinada** (`AvisoUrgente`) | variantes de esa lógica |
| **Implementación** (`Canal`) | interfaz de las operaciones primitivas |
| **Implementaciones concretas** | código específico de cada plataforma |
| **Cliente** | une una abstracción con una implementación |

## Implementación

```typescript
interface Canal { enviar(texto: string): string }                 // implementación
class Correo implements Canal { enviar(t: string) { return `correo → ${t}` } }
class Sms implements Canal { enviar(t: string) { return `sms → ${t.slice(0, 20)}` } }

class Aviso {                                                    // abstracción
  protected canal: Canal
  constructor(canal: Canal) { this.canal = canal }
  notificar(m: string) { return this.canal.enviar(m) }
  cambiarCanal(c: Canal) { this.canal = c }
}
class AvisoUrgente extends Aviso {                                // abstracción refinada
  notificar(m: string) { return this.canal.enviar(`¡URGENTE! ${m}`) }
}
// 2 abstracciones × 2 implementaciones = 4 combinaciones con 4 clases (no 4 subclases combinadas)
console.log(new Aviso(new Correo()).notificar('Tu pedido salió'))
const u = new AvisoUrgente(new Sms()); console.log(u.notificar('Tu pedido llega hoy a las 15:00'))
u.cambiarCanal(new Correo()); console.log(u.notificar('Cambio en ejecución'))
```

Salida:

```text
correo → Tu pedido salió
sms → ¡URGENTE! Tu pedido 
correo → ¡URGENTE! Cambio en ejecución
```

Dos tipos de aviso y dos canales dan cuatro combinaciones con **cuatro** clases. Con herencia serían cuatro clases combinadas, y seis con un canal más; con el puente, cinco. El canal además se cambia **en ejecución**.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Una clase monolítica tiene muchas variantes de una funcionalidad | por ejemplo, trabajar con varios motores de base de datos |
| Hay que extender una clase en **dimensiones independientes** | una jerarquía por dimensión |
| Se necesita cambiar de implementación en ejecución | basta reasignar la referencia |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| clases independientes de la plataforma | complica el código si la clase ya era cohesiva |
| el cliente trabaja con abstracciones de alto nivel |  |
| abstracciones e implementaciones nuevas por separado |  |

## Relación con otros patrones

- Se diseña por adelantado, a diferencia de **Adapter**.
- **State**, **Strategy** y Bridge tienen estructuras casi iguales (composición y delegación) y resuelven problemas distintos.
- Con **Abstract Factory**: cuando ciertas abstracciones solo valen con ciertas implementaciones.
- Con **Builder**: la directora es la abstracción y los constructores las implementaciones.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Interfaz | **componente × tema**: los componentes usan tokens con nombre de función y el tema los reasigna (*19-paletas-para-interfaz* (segundo cerebro)) |
| Persistencia | el repositorio (abstracción) y el driver de cada base (implementación) |
| Multiplataforma | la misma lógica de interfaz sobre distintas API de sistema |

---

## Notas relacionadas

- [[Patrones estructurales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Bridge y cuál es su idea central?
2. ¿Cuándo conviene usar Bridge y cuándo no?
3. ¿Qué costo o desventaja trae Bridge?
4. ¿Con qué otro patrón se relaciona o se confunde Bridge, y en qué se diferencian?
