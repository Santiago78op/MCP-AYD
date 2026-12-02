---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones estructurales (una página por patrón: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/14-patrones-estructurales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Facade

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: fachada.*

> Proporciona una interfaz simplificada a una biblioteca, un framework o cualquier otro grupo complejo de clases.

**El problema.** Para usar una librería sofisticada hay que crear muchos objetos, respetar dependencias y llamar métodos en cierto orden. La lógica de negocio queda atada a esos detalles.

**La solución.** Una clase **fachada** que expone solo lo que el cliente necesita y sabe a quién dirigir cada pedido. Ofrece menos que el subsistema completo, y esa es la gracia.

## Estructura

```mermaid
classDiagram
    class Tienda {
      +comprar(libroId, monto, dir, correo)
    }
    Cliente ..> Tienda
    Tienda --> Inventario
    Tienda --> Pagos
    Tienda --> Envios
    Tienda --> Correos
```

| Participante | Rol |
|---|---|
| **Fachada** (`Tienda`) | sabe a dónde va cada pedido y en qué orden |
| **Fachada adicional** (opcional) | evita que una sola fachada se llene de funciones sin relación |
| **Subsistema** | las clases reales; **no saben** que la fachada existe |
| **Cliente** | usa la fachada en vez del subsistema |

## Implementación

```typescript
class Inventario { reservar(id: number) { return `reservado ${id}` } }
class Pagos { cobrar(monto: number) { return `cobrado Q${monto}` } }
class Envios { programar(dir: string) { return `envío a ${dir}` } }
class Correos { confirmar(a: string) { return `confirmación a ${a}` } }

class Tienda {                                       // fachada: una entrada simple
  private inv = new Inventario(); private pagos = new Pagos(); private envios = new Envios(); private correos = new Correos()
  comprar(libroId: number, monto: number, dir: string, correo: string): string[] {
    return [this.inv.reservar(libroId), this.pagos.cobrar(monto), this.envios.programar(dir), this.correos.confirmar(correo)]   // conoce el orden
  }
}
console.log(new Tienda().comprar(7, 120, 'Zona 10', 'ana@correo.com').join(' → '))
```

Salida:

```text
reservado 7 → cobrado Q120 → envío a Zona 10 → confirmación a ana@correo.com
```

El cliente hace una llamada; la fachada conoce los cuatro pasos y su orden.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Se necesita una interfaz limitada pero directa a un subsistema complejo | los subsistemas se complican con el tiempo |
| Se quiere estructurar un subsistema en **capas** | una fachada por nivel; los subsistemas se hablan solo por fachadas |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| aísla al código de la complejidad del subsistema | puede volverse un **objeto todopoderoso** acoplado a toda la aplicación |

## Relación con otros patrones

- **Adapter** hace usable una interfaz existente y envuelve un objeto; Facade define una **nueva** y abarca un subsistema.
- **Mediator** también organiza la colaboración entre clases, pero sus componentes **lo conocen** y hablan a través de él; el subsistema ignora a la fachada.
- **Proxy** tiene la misma interfaz que su servicio; la fachada no.
- Suele ser **Singleton**.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Frontend | un cliente `api.libros.listar()` delante de `fetch`, cabeceras, errores y reintentos |
| Librerías | jQuery fue una fachada sobre el DOM |
| AYD2 | es el patrón de diseño que, a escala de sistema, se vuelve el patrón arquitectónico **API Gateway**: una sola puerta delante de muchos servicios. También es la interfaz de cada capa en el estilo en capas ([[Arquitectura en capas]]) |

---

## Notas relacionadas

- [[Patrones estructurales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Facade y cuál es su idea central?
2. ¿Cuándo conviene usar Facade y cuándo no?
3. ¿Qué costo o desventaja trae Facade?
4. ¿Con qué otro patrón se relaciona o se confunde Facade, y en qué se diferencian?
