---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software*, capítulo de patrones arquitectónicos (DTO · DAO · Polling · Webhook · Store and forward) Contraste: Martin Fowler — *Patterns of Enterprise Application Architecture*, Data Transfer Object · Hohpe y Woolf — *Enterprise Integration Patterns*, Guaranteed Delivery · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/17-patrones-arquitectonicos-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Data Access Object (DAO)

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. Polling y Webhook corren sobre servidores HTTP de verdad.


> Encapsula la lógica de acceso a datos y la separa por completo de los objetos de negocio, de modo que la aplicación trabaje con distintas fuentes de datos sin que la capa de negocio conozca los detalles.

*Fuente de la definición: Blancarte; el patrón viene del catálogo *Core J2EE Patterns*.*

**El problema.** Cuando la lógica de negocio y las consultas viven en el mismo método, los métodos se vuelven largos, el código depende de la librería de una base concreta, y cambiar o sumar una fuente de datos (relacional, NoSQL, un archivo, un servicio) obliga a reescribir negocio.

**La solución.** Una **interfaz** con las operaciones de acceso (buscar, guardar, borrar, listar) y una implementación por fuente de datos. La capa de negocio recibe la interfaz y se ocupa solo de reglas.

## Cómo funciona

```mermaid
classDiagram
    class ServicioCatalogo {
      -dao LibroDao
      +aplicarDescuento(id, porcentaje)
    }
    class LibroDao {
      <<interface>>
      +buscarPorId(id)
      +guardar(libro)
      +listar()
    }
    ServicioCatalogo --> LibroDao
    LibroDao <|.. LibroDaoMemoria
    LibroDao <|.. LibroDaoArchivo
    LibroDaoArchivo --> Archivo : fuente de datos
```

| Participante | Rol |
|---|---|
| **Objeto de negocio** (`ServicioCatalogo`) | las reglas; delega los datos en el DAO |
| **DAO** (`LibroDao`) | la interfaz de acceso |
| **Objeto de transferencia** (`Libro`) | el dato que va y viene |
| **Fuente de datos** | base, archivo o servicio externo |

## Implementación

```typescript
import { mkdtempSync, readFileSync, writeFileSync, existsSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
interface Libro { id: number; titulo: string; precio: number }
interface LibroDao {                                  // la capa de negocio solo conoce esto
  buscarPorId(id: number): Libro | undefined
  guardar(libro: Libro): void
  listar(): Libro[]
}
class LibroDaoMemoria implements LibroDao {
  private datos = new Map<number, Libro>()
  buscarPorId(id: number) { return this.datos.get(id) }
  guardar(l: Libro) { this.datos.set(l.id, l) }
  listar() { return [...this.datos.values()] }
}
class LibroDaoArchivo implements LibroDao {
  private ruta: string
  constructor(ruta: string) { this.ruta = ruta }
  private leer(): Libro[] { return existsSync(this.ruta) ? JSON.parse(readFileSync(this.ruta, 'utf8')) : [] }
  buscarPorId(id: number) { return this.leer().find(l => l.id === id) }
  guardar(l: Libro) { writeFileSync(this.ruta, JSON.stringify([...this.leer().filter(x => x.id !== l.id), l])) }
  listar() { return this.leer() }
}
class ServicioCatalogo {                              // lógica de negocio, sin SQL ni archivos
  private dao: LibroDao
  constructor(dao: LibroDao) { this.dao = dao }
  aplicarDescuento(id: number, porcentaje: number) {
    const libro = this.dao.buscarPorId(id)
    if (!libro) throw new Error(`No existe el libro ${id}`)
    this.dao.guardar({ ...libro, precio: libro.precio * (1 - porcentaje / 100) })
  }
}
for (const [nombre, dao] of [['memoria', new LibroDaoMemoria()], ['archivo', new LibroDaoArchivo(join(mkdtempSync(join(tmpdir(), 'dao-')), 'libros.json'))]] as const) {
  dao.guardar({ id: 1, titulo: 'Rayuela', precio: 120 })
  new ServicioCatalogo(dao).aplicarDescuento(1, 25)
  console.log(nombre.padEnd(8), dao.listar())
}
```

Salida:

```text
memoria  [ { id: 1, titulo: 'Rayuela', precio: 90 } ]
archivo  [ { id: 1, titulo: 'Rayuela', precio: 90 } ]
```

El mismo `ServicioCatalogo` aplicó el descuento sobre dos almacenamientos distintos **sin cambiar una línea**. La implementación en memoria es además lo que permite probar la lógica sin base de datos.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Cualquier aplicación con acceso a datos | separa reglas de consultas |
| La fuente de datos puede cambiar, o hay varias | una implementación por fuente |
| Se quiere probar la lógica de negocio sin la base | un DAO de prueba |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| responsabilidades separadas | más clases |
| se cambia de fuente de datos sin tocar el negocio | con una sola fuente estable puede parecer de más |
| facilita las pruebas unitarias | capa de mapeo entre filas y objetos |
| el código de negocio queda legible |  |

## Por qué es arquitectónico y con qué se implementa

Es la frontera entre la **capa de negocio** y la **capa de datos** del estilo en capas ([[Arquitectura en capas]]): toda la aplicación llega a los datos por ahí. Cambiar esa interfaz arrastra a los servicios que la usan.

| Se implementa con | Dónde |
|---|---|
| **Abstract Factory** | Blancarte recomienda combinarlo: la fábrica decide en ejecución qué familia de DAO instanciar, y se cambia de fuente sin tocar el código ([[Patrones creacionales]]) |
| **Strategy / Bridge** | la interfaz con implementaciones intercambiables |
| **Object Pool** | el pool de conexiones que usa el DAO |
| **Proxy** | caché o carga diferida delante del DAO |

El patrón **Repository** es su pariente cercano: el DAO habla de tablas y operaciones de datos; el repositorio, de colecciones de objetos del dominio. En Django, el ORM cumple este papel.

---

## Notas relacionadas

- [[Patrones arquitectónicos I]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Data Access Object (DAO) y cómo funciona?
2. ¿Por qué Data Access Object (DAO) es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Data Access Object (DAO) y qué costo trae?
