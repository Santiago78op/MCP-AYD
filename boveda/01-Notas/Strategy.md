---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (una página por patrón: Iterator, Command, Observer, Template Method, Strategy, Chain of Responsibility) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/15-patrones-de-comportamiento-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Strategy

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: estrategia.*

> Permite definir una familia de algoritmos, colocar cada uno de ellos en una clase separada y hacer sus objetos intercambiables.

**El problema.** Una aplicación de navegación empieza con rutas en auto; después suma a pie, en transporte público y en bicicleta. Cada algoritmo engorda la clase principal y cada cambio arriesga a romper los otros.

**La solución.** Cada algoritmo va a su propia clase, la **estrategia**, todas con la misma interfaz. El **contexto** guarda una referencia a una y le delega. No elige: la estrategia se la da el cliente.

## Estructura

```mermaid
classDiagram
    class Reserva {
      -tarifa Tarifa
      +cambiarTarifa(t)
      +total()
    }
    class Tarifa {
      <<interface>>
      +calcular(dias, precioDia)
    }
    Reserva o--> Tarifa : delega
    Tarifa <|.. TarifaDiaria
    Tarifa <|.. TarifaSemanal
    Tarifa <|.. TarifaMensual
```

| Participante | Rol |
|---|---|
| **Contexto** (`Reserva`) | guarda una estrategia y la usa por su interfaz |
| **Estrategia** (`Tarifa`) | la interfaz común |
| **Estrategias concretas** | una variante del algoritmo cada una |
| **Cliente** | crea la estrategia y se la pasa al contexto |

## Implementación

```typescript
interface Tarifa { calcular(dias: number, precioDia: number): number }
class TarifaDiaria implements Tarifa { calcular(d: number, p: number) { return d * p } }
class TarifaSemanal implements Tarifa {              // descuento solo sobre bloques completos de 7 días
  calcular(d: number, p: number) { const semanas = Math.floor(d / 7); return semanas * 7 * p * 0.85 + (d % 7) * p }
}
class TarifaMensual implements Tarifa { calcular(d: number, p: number) { return d >= 30 ? d * p * 0.7 : d * p } }

class Reserva {                                      // contexto
  private tarifa: Tarifa; dias: number; precioDia: number
  constructor(tarifa: Tarifa, dias: number, precioDia: number) { this.tarifa = tarifa; this.dias = dias; this.precioDia = precioDia }
  cambiarTarifa(t: Tarifa) { this.tarifa = t }       // la elige el cliente, desde afuera
  total() { return this.tarifa.calcular(this.dias, this.precioDia) }
}
const r = new Reserva(new TarifaDiaria(), 10, 100); console.log('diaria: ', r.total())
r.cambiarTarifa(new TarifaSemanal()); console.log('semanal:', r.total())
r.cambiarTarifa(new TarifaMensual()); console.log('mensual:', r.total())

// En JS una estrategia suele ser simplemente una función
const libros = [{ t: 'Rayuela', p: 120 }, { t: 'Aleph', p: 150 }]
const porPrecio = (a: { p: number }, b: { p: number }) => a.p - b.p
console.log([...libros].sort(porPrecio).map(l => l.t), [...libros].sort((a, b) => a.t.localeCompare(b.t)).map(l => l.t))
```

Salida:

```text
diaria:  1000
semanal: 895
mensual: 1000
[ 'Rayuela', 'Aleph' ] [ 'Aleph', 'Rayuela' ]
```

La orden es siempre `total()`; cambia la fórmula. En la semanal, diez días son siete con descuento más tres a precio pleno: `7 × 100 × 0,85 + 3 × 100 = 895`. Esa regla vive en **una** clase. La última línea muestra la forma funcional: en JavaScript una estrategia suele ser una función.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Se quieren usar distintas variantes de un algoritmo y cambiarlas en ejecución | se reasigna la estrategia |
| Hay muchas clases parecidas que solo difieren en cómo hacen algo | se extrae lo que varía |
| Se quiere aislar la lógica de negocio de los detalles de un algoritmo | el contexto no los conoce |
| Hay un condicional enorme que elige entre variantes | cada rama pasa a una clase |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| algoritmos intercambiables en ejecución | complejidad innecesaria con dos algoritmos que casi no cambian |
| aísla los detalles de implementación | el **cliente** tiene que conocer las diferencias para elegir |
| composición en lugar de herencia | en lenguajes con funciones de primera clase alcanza con pasar una función |
| estrategias nuevas sin tocar el contexto |  |

## Relación con otros patrones

- **State** es una extensión de Strategy: los estados se conocen entre sí y disparan transiciones; las estrategias casi nunca se conocen.
- **Command** convierte cualquier operación en objeto; Strategy describe formas alternativas de hacer lo mismo.
- **Decorator** cambia la piel; Strategy, las entrañas.
- **Template Method** usa herencia y es estático; Strategy usa composición y es dinámico.
- **Bridge**, State y Strategy comparten estructura.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| JavaScript | la función de comparación de `sort`; un validador por tipo de campo |
| Interfaz | las **variantes** de un componente: un mapa de clases completas indexado por variante (*36-typescript-patrones-y-errores* (segundo cerebro)) |
| Pagos | tarjeta, transferencia, efectivo tras la misma interfaz |
| **Tu Práctica 1 de AYD2 (AutoRent)** | `TarifaDiaria`, `TarifaSemanal` y `TarifaMensual`: tres planes que cobran distinto. Sin el patrón, `calcular_total` tendría un `if` por plan. Agregar un plan quincenal son tres pasos sin tocar `Reserva`: una clase, una entrada en el catálogo y una fila en la tabla |

---

## Notas relacionadas

- [[Patrones de comportamiento I]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Strategy y cuál es su idea central?
2. ¿Cuándo conviene usar Strategy y cuándo no?
3. ¿Qué costo o desventaja trae Strategy?
4. ¿Con qué otro patrón se relaciona o se confunde Strategy, y en qué se diferencian?
