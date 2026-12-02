---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones creacionales (una página por patrón: Factory Method, Abstract Factory, Singleton, Builder, Prototype) · SourceMaking — Object Pool Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/13-patrones-creacionales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Object Pool

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: pool de objetos.* No está en GoF; lo agrega la lista del curso.

> Reutiliza objetos caros de crear en vez de instanciarlos cada vez. Rinde cuando el costo de inicialización es alto, la tasa de creación es alta y la cantidad en uso simultáneo es baja.

**El problema.** Abrir una conexión a la base, crear un hilo o reservar un búfer grande es lento. Hacerlo en cada petición y descartarlo después desperdicia casi todo ese trabajo.

**La solución.** Un **pool** guarda los objetos ya creados. El cliente **adquiere** uno, lo usa y lo **libera**; el pool lo limpia y lo deja disponible. Puede crecer hasta un máximo.

## Estructura

```mermaid
classDiagram
    class PoolConexiones {
      -libres Conexion[]
      -maximo
      +adquirir() Conexion
      +liberar(c)
    }
    class Conexion {
      +ejecutar(sql)
      +reiniciar()
    }
    PoolConexiones o-- Conexion : administra
```

| Participante | Rol |
|---|---|
| **Reutilizable** (`Conexion`) | el objeto caro |
| **Pool** (`PoolConexiones`) | entrega con `adquirir`, recibe con `liberar`, respeta un máximo |
| **Cliente** | pide, usa y devuelve |

## Implementación

```typescript
class Conexion {
  id: number; consultas = 0
  constructor(id: number) { this.id = id; console.log(`  (abriendo conexión ${id}: caro)`) }
  ejecutar(sql: string) { this.consultas++; return `c${this.id}: ${sql}` }
  reiniciar() { this.consultas = 0 }
}
class PoolConexiones {
  private libres: Conexion[] = []; private creadas = 0; private maximo: number
  constructor(maximo: number) { this.maximo = maximo }
  adquirir(): Conexion {
    const libre = this.libres.pop()
    if (libre) return libre
    if (this.creadas >= this.maximo) throw new Error('Pool agotado')
    return new Conexion(++this.creadas)
  }
  liberar(c: Conexion) { c.reiniciar(); this.libres.push(c) }       // se limpia antes de reutilizar
  get total() { return this.creadas }
}
const pool = new PoolConexiones(2)
const c1 = pool.adquirir(); console.log(c1.ejecutar('SELECT 1')); pool.liberar(c1)
const c2 = pool.adquirir(); console.log(c2.ejecutar('SELECT 2'), '| misma conexión:', c1 === c2)
const c3 = pool.adquirir()
try { pool.adquirir() } catch (e) { console.log((e as Error).message) }
pool.liberar(c2); pool.liberar(c3)
console.log('conexiones creadas en total:', pool.total)
```

Salida:

```text
  (abriendo conexión 1: caro)
c1: SELECT 1
c1: SELECT 2 | misma conexión: true
  (abriendo conexión 2: caro)
Pool agotado
conexiones creadas en total: 2
```

Dos consultas usaron **la misma** conexión: se abrió una sola vez. Al llegar al máximo, el pool rechaza. Lo esencial es `reiniciar()` al liberar: un objeto devuelto sucio filtra datos de un cliente al siguiente.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Crear el objeto es costoso | conexiones, hilos, búferes |
| Se crean y destruyen con mucha frecuencia | el ahorro se acumula |
| Pocos están en uso a la vez | un pool chico alcanza |
| Hay un límite del recurso que respetar | el máximo del pool protege al servidor |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| ahorra el costo de creación | hay que **reiniciar el estado** al devolver |
| pone un tope al uso de un recurso | olvidarse de liberar agota el pool |
|  | más complejidad; con objetos baratos no se justifica |

## Relación con otros patrones

- **Factory Method** encapsula la creación pero no sigue al objeto después; el pool administra su ciclo de vida.
- Suele implementarse como **Singleton**.
- **Flyweight** comparte objetos **inmutables** entre muchos a la vez; el pool presta objetos **mutables** a uno por vez.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Bases de datos | el pool de conexiones de cualquier driver u ORM |
| Servidores | pools de hilos y de procesos |
| Interfaces | **listas virtualizadas**: se reutilizan los mismos nodos del DOM al desplazar |
| Videojuegos | proyectiles y partículas reciclados |

Al dimensionar un despliegue, el tamaño del pool es una decisión de arquitectura: cada instancia de la aplicación multiplica las conexiones abiertas contra la base ([[Arquitectura en la nube]]).

---

## Notas relacionadas

- [[Patrones creacionales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Object Pool y cuál es su idea central?
2. ¿Cuándo conviene usar Object Pool y cuándo no?
3. ¿Qué costo o desventaja trae Object Pool?
4. ¿Con qué otro patrón se relaciona o se confunde Object Pool, y en qué se diferencian?
