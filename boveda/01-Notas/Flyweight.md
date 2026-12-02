---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones estructurales (una página por patrón: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/14-patrones-estructurales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Flyweight

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: peso mosca, peso ligero, caché.*

> Permite mantener más objetos dentro de la cantidad disponible de memoria RAM compartiendo las partes comunes del estado entre varios objetos.

**El problema.** Un videojuego con partículas: cada bala, misil y esquirla es un objeto con todos sus datos, incluido el sprite. En una máquina modesta la memoria se agota.

**La solución.** Separar el estado en dos. El **intrínseco** no cambia y se repite (color, sprite): va a un objeto compartido e **inmutable**. El **extrínseco** es propio de cada instancia (posición, velocidad): queda afuera y se pasa por parámetro. Una **fábrica** entrega el flyweight existente o lo crea.

## Estructura

```mermaid
classDiagram
    class TipoArbol {
      +nombre
      +color
      +textura
      +dibujar(x, y)
    }
    class FabricaTipos {
      -tipos Map
      +obtener(nombre, color)$ TipoArbol
    }
    class Arbol {
      +x
      +y
      +tipo TipoArbol
    }
    FabricaTipos o--> TipoArbol : reutiliza
    Arbol --> TipoArbol : comparte
```

| Participante | Rol |
|---|---|
| **Flyweight** (`TipoArbol`) | el estado intrínseco, compartido e inmutable |
| **Contexto** (`Arbol`) | el estado extrínseco más una referencia al flyweight |
| **Fábrica flyweight** | busca uno existente antes de crear |
| **Cliente** | guarda o calcula el estado extrínseco |

## Implementación

```typescript
class TipoArbol {                                    // estado intrínseco: compartido e inmutable
  readonly nombre: string; readonly color: string; readonly textura: string
  constructor(nombre: string, color: string) { this.nombre = nombre; this.color = color; this.textura = 'x'.repeat(10_000) }
  dibujar(x: number, y: number) { return `${this.nombre} en (${x},${y})` }       // el extrínseco llega por parámetro
}
class FabricaTipos {
  private static tipos = new Map<string, TipoArbol>()
  static obtener(nombre: string, color: string) {
    const clave = `${nombre}-${color}`
    let t = FabricaTipos.tipos.get(clave)
    if (!t) { t = new TipoArbol(nombre, color); FabricaTipos.tipos.set(clave, t) }
    return t
  }
  static get cantidad() { return FabricaTipos.tipos.size }
}
interface Arbol { x: number; y: number; tipo: TipoArbol }      // contexto: estado extrínseco + referencia
const bosque: Arbol[] = []
for (let i = 0; i < 100_000; i++) bosque.push({ x: i % 300, y: i % 200, tipo: FabricaTipos.obtener(i % 2 ? 'pino' : 'roble', 'verde') })
console.log('árboles:', bosque.length, '| objetos TipoArbol:', FabricaTipos.cantidad)
console.log(bosque[3].tipo === bosque[5].tipo, bosque[3].tipo.dibujar(bosque[3].x, bosque[3].y))
console.log(`textura compartida: ${FabricaTipos.cantidad * 10_000} caracteres en vez de ${bosque.length * 10_000}`)
```

Salida:

```text
árboles: 100000 | objetos TipoArbol: 2
true pino en (3,3)
textura compartida: 20000 caracteres en vez de 1000000000
```

Cien mil árboles usan **dos** objetos de tipo. Medido aparte con la misma cantidad de objetos: compartiendo la textura, el proceso creció **5 MB**; con una textura propia por objeto, **970 MB**.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| La aplicación crea una cantidad enorme de objetos similares | y eso agota la memoria |
| Los objetos tienen estado repetido que se puede extraer | si no hay duplicación, no hay nada que compartir |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| ahorra mucha memoria | cambia memoria por tiempo de CPU si el estado extrínseco se recalcula |
|  | el código se complica y cuesta más de entender |

## Relación con otros patrones

- Las hojas de un **Composite** pueden ser flyweights.
- **Facade** es un objeto para un subsistema entero; Flyweight son muchos objetos chicos.
- Se parece a **Singleton**, pero admite varias instancias y son inmutables.
- A diferencia de un **Object Pool**, el objeto no se presta: se comparte.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| El lenguaje | las cadenas iguales suelen compartirse en memoria |
| Interfaz | un sprite de íconos SVG referenciado con `<use>`; las clases utilitarias de CSS (*26-tailwind-css* (segundo cerebro)): la regla se escribe una vez y la usan miles de elementos |
| Editores | un objeto por glifo y estilo, no por cada letra del documento |
| Juegos y mapas | texturas y mallas compartidas |

---

## Notas relacionadas

- [[Patrones estructurales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Flyweight y cuál es su idea central?
2. ¿Cuándo conviene usar Flyweight y cuándo no?
3. ¿Qué costo o desventaja trae Flyweight?
4. ¿Con qué otro patrón se relaciona o se confunde Flyweight, y en qué se diferencian?
