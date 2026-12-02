---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (una página por patrón: Iterator, Command, Observer, Template Method, Strategy, Chain of Responsibility) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/15-patrones-de-comportamiento-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Iterator

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: iterador.*

> Permite recorrer elementos de una colección sin exponer su representación subyacente (lista, pila, árbol, etc.).

**El problema.** Las colecciones tienen estructuras distintas: listas, árboles, grafos. Recorrer un árbol puede hacerse en profundidad o en anchura. Meter todos los recorridos en la colección la ensucia, y el cliente queda atado a cada estructura.

**La solución.** Sacar el recorrido a un objeto **iterador** que guarda su propio avance. Varios iteradores pueden recorrer la misma colección a la vez, y todos ofrecen la misma interfaz.

## Estructura

```mermaid
classDiagram
    class Iterable {
      <<interface>>
      +iterator() Iterator
    }
    class Iterator {
      <<interface>>
      +next()
    }
    class Arbol {
      -raiz Nodo
      +iterator()
      +enAnchura()
    }
    Iterable <|.. Arbol
    Arbol ..> Iterator : crea
    Cliente ..> Iterable
    Cliente ..> Iterator
```

| Participante | Rol |
|---|---|
| **Interfaz iteradora** | obtener el siguiente, saber si terminó |
| **Iteradores concretos** | un algoritmo de recorrido cada uno, con su estado |
| **Interfaz colección** | método que devuelve un iterador |
| **Colección concreta** (`Arbol`) | devuelve el iterador que le corresponde |
| **Cliente** | recorre sin saber qué estructura hay debajo |

## Implementación

```typescript
class Nodo { valor: number; hijos: Nodo[]; constructor(valor: number, hijos: Nodo[] = []) { this.valor = valor; this.hijos = hijos } }
class Arbol implements Iterable<number> {
  private raiz: Nodo
  constructor(raiz: Nodo) { this.raiz = raiz }
  *[Symbol.iterator](): Iterator<number> { yield* this.enProfundidad(this.raiz) }       // el protocolo del lenguaje
  private *enProfundidad(n: Nodo): Generator<number> { yield n.valor; for (const h of n.hijos) yield* this.enProfundidad(h) }
  *enAnchura(): Generator<number> { const cola = [this.raiz]; while (cola.length) { const n = cola.shift()!; yield n.valor; cola.push(...n.hijos) } }
}
const arbol = new Arbol(new Nodo(1, [new Nodo(2, [new Nodo(4), new Nodo(5)]), new Nodo(3, [new Nodo(6)])]))
console.log('profundidad:', [...arbol].join(' '))
console.log('anchura:    ', [...arbol.enAnchura()].join(' '))
const it = arbol[Symbol.iterator](); console.log(it.next().value, it.next().value, '… se puede pausar y seguir')
let suma = 0; for (const v of arbol) suma += v; console.log('suma con for…of:', suma)
```

Salida:

```text
profundidad: 1 2 4 5 3 6
anchura:     1 2 3 4 5 6
1 2 … se puede pausar y seguir
suma con for…of: 21
```

El mismo árbol se recorre de dos formas sin que el cliente conozca los nodos. El iterador se puede **pausar** y retomar. En TypeScript el patrón ya es parte del lenguaje: implementar `Symbol.iterator` hace que la clase funcione con `for…of` y con el operador de propagación.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| La colección tiene una estructura compleja que conviene ocultar | por comodidad o por seguridad |
| Se repite código de recorrido por toda la aplicación | se concentra en el iterador |
| El código debe recorrer estructuras distintas o desconocidas de antemano | una sola interfaz para todas |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| saca los algoritmos de recorrido a clases propias | excesivo para colecciones simples |
| colecciones e iteradores nuevos sin tocar lo existente | puede ser menos eficiente que recorrer directo |
| recorridos en paralelo, cada uno con su estado |  |
| el recorrido se puede pausar y continuar |  |

## Relación con otros patrones

- Recorre árboles **Composite**.
- Con **Factory Method**: cada colección devuelve su iterador.
- Con **Memento**: guardar el punto del recorrido para volver.
- Con **Visitor**: recorrer una estructura y aplicarle una operación.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| El lenguaje | `for…of`, generadores (`function*`), `Map`, `Set`, `NodeList` |
| Datos | recorrer una API paginada como si fuera una lista: un generador asíncrono que pide la página siguiente al llegar al final |
| Bases de datos | los cursores |

---

## Notas relacionadas

- [[Patrones de comportamiento I]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Iterator y cuál es su idea central?
2. ¿Cuándo conviene usar Iterator y cuándo no?
3. ¿Qué costo o desventaja trae Iterator?
4. ¿Con qué otro patrón se relaciona o se confunde Iterator, y en qué se diferencian?
