---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones estructurales (una página por patrón: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/14-patrones-estructurales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Adapter

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: adaptador, envoltorio (*wrapper*).*

> Permite la colaboración entre objetos con interfaces incompatibles.

**El problema.** Una aplicación trabaja con XML y necesita una librería de análisis que solo acepta JSON. No se puede modificar la librería: es de terceros.

**La solución.** Un objeto **adaptador** implementa la interfaz que el cliente espera y, por dentro, traduce cada llamada al formato del servicio. Ninguno de los dos se entera de que el otro es distinto.

## Estructura

```mermaid
classDiagram
    class PasarelaPago {
      <<interface>>
      +cobrar(monto)
    }
    class AdaptadorPagoViejo {
      -servicio PagoViejo
      +cobrar(monto)
    }
    class PagoViejo {
      +procesarEnCentavos(centavos, moneda)
    }
    PasarelaPago <|.. AdaptadorPagoViejo
    AdaptadorPagoViejo --> PagoViejo : envuelve
    Cliente ..> PasarelaPago
```

| Participante | Rol |
|---|---|
| **Cliente** | contiene la lógica de negocio |
| **Interfaz con el cliente** (`PasarelaPago`) | el protocolo que el cliente espera |
| **Servicio** (`PagoViejo`) | la clase útil pero incompatible: de terceros o heredada |
| **Adaptadora** | implementa la interfaz del cliente y envuelve al servicio |

## Implementación

```typescript
interface PasarelaPago { cobrar(montoQuetzales: number): string }              // lo que espera mi código
class PagoViejo { procesarEnCentavos(centavos: number, moneda: string) { return `OK ${centavos} ${moneda}` } }   // servicio ajeno
class AdaptadorPagoViejo implements PasarelaPago {
  private servicio: PagoViejo
  constructor(servicio: PagoViejo) { this.servicio = servicio }
  cobrar(monto: number) { return this.servicio.procesarEnCentavos(Math.round(monto * 100), 'GTQ') }      // traduce
}
function finalizarCompra(p: PasarelaPago, total: number) { return p.cobrar(total) }
console.log(finalizarCompra(new AdaptadorPagoViejo(new PagoViejo()), 149.9))

// En frontend: adaptar la forma de una API a la del modelo de la vista
const aLibro = (dto: { book_id: number; title: string; price_cents: number }) => ({ id: dto.book_id, titulo: dto.title, precio: dto.price_cents / 100 })
console.log(aLibro({ book_id: 7, title: 'Rayuela', price_cents: 12000 }))
```

Salida:

```text
OK 14990 GTQ
{ id: 7, titulo: 'Rayuela', precio: 120 }
```

El adaptador convirtió quetzales a centavos y agregó la moneda. Es el **adaptador de objetos** (por composición); el de clases usa herencia múltiple y casi no se ve fuera de C++.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Se quiere usar una clase existente cuya interfaz no es compatible con el resto | una capa traductora entre el código propio y lo heredado o ajeno |
| Varias subclases carecen de una función común que no se puede subir a la superclase | el adaptador la agrega envolviendo |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| separa la conversión de la lógica de negocio | más interfaces y clases |
| adaptadores nuevos sin tocar al cliente | a veces es más simple cambiar el servicio, si se puede |

## Relación con otros patrones

- **Bridge** se diseña **antes**, para que las partes evolucionen por separado; Adapter se aplica **después**, a algo que ya existe.
- Adapter **cambia** la interfaz; **Decorator** la mantiene o amplía; **Proxy** la deja idéntica.
- **Facade** define una interfaz nueva para todo un subsistema; Adapter hace usable la de un objeto.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Frontend | convertir la respuesta de una API al modelo de la vista (segunda parte del ejemplo) |
| Integraciones | envolver un SDK de pagos o de mapas tras una interfaz propia |
| AYD2 | es el patrón de diseño detrás del patrón arquitectónico **DTO**: los datos cambian de forma al cruzar una frontera |

Regla práctica: **nunca dejar que la forma de una API externa se filtre al resto del código**. Si la API cambia, se toca el adaptador y nada más.

---

## Notas relacionadas

- [[Patrones estructurales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Adapter y cuál es su idea central?
2. ¿Cuándo conviene usar Adapter y cuándo no?
3. ¿Qué costo o desventaja trae Adapter?
4. ¿Con qué otro patrón se relaciona o se confunde Adapter, y en qué se diferencian?
