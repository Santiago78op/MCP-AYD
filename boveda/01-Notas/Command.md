---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (una página por patrón: Iterator, Command, Observer, Template Method, Strategy, Chain of Responsibility) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/15-patrones-de-comportamiento-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Command

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: comando, orden, acción, transacción.*

> Convierte una solicitud en un objeto independiente que contiene toda la información sobre la solicitud. Eso permite parametrizar métodos con distintas solicitudes, retrasar o poner en cola su ejecución y soportar operaciones que se pueden deshacer.

**El problema.** Un editor con muchos botones. Hacer una subclase de botón por acción ata la interfaz a la lógica de negocio, y además la misma operación (copiar) se dispara desde un botón, un menú y un atajo: el código se duplica.

**La solución.** Una capa intermedia: cada acción es un **objeto comando** con un único método `ejecutar`. El botón, el menú y el atajo guardan una referencia al mismo comando y lo disparan sin saber qué hace ni quién lo resuelve.

## Estructura

```mermaid
classDiagram
    class Comando {
      <<interface>>
      +ejecutar()
      +deshacer()
    }
    class Agregar {
      -carrito
      -item
    }
    class Vaciar {
      -carrito
      -respaldo
    }
    class Historial {
      -hechos Comando[]
      +correr(c)
      +deshacer()
      +rehacer()
    }
    Comando <|.. Agregar
    Comando <|.. Vaciar
    Historial o--> Comando : invoca
    Agregar --> Carrito : receptor
    Vaciar --> Carrito : receptor
```

| Participante | Rol |
|---|---|
| **Emisora o invocadora** (`Historial`) | dispara el comando; no conoce al receptor |
| **Comando** | interfaz con `ejecutar` |
| **Comandos concretos** | guardan los parámetros y la referencia al receptor |
| **Receptora** (`Carrito`) | hace el trabajo real |
| **Cliente** | crea los comandos y los conecta |

## Implementación

```typescript
interface Comando { ejecutar(): void; deshacer(): void }
class Carrito { items: string[] = [] }
class Agregar implements Comando {
  private carrito: Carrito; private item: string
  constructor(carrito: Carrito, item: string) { this.carrito = carrito; this.item = item }
  ejecutar() { this.carrito.items.push(this.item) }
  deshacer() { this.carrito.items.splice(this.carrito.items.lastIndexOf(this.item), 1) }
}
class Vaciar implements Comando {
  private carrito: Carrito; private respaldo: string[] = []
  constructor(carrito: Carrito) { this.carrito = carrito }
  ejecutar() { this.respaldo = [...this.carrito.items]; this.carrito.items = [] }
  deshacer() { this.carrito.items = [...this.respaldo] }
}
class Historial {                                    // invocador: no sabe qué hace cada comando
  private hechos: Comando[] = []; private deshechos: Comando[] = []
  correr(c: Comando) { c.ejecutar(); this.hechos.push(c); this.deshechos = [] }
  deshacer() { const c = this.hechos.pop(); if (c) { c.deshacer(); this.deshechos.push(c) } }
  rehacer() { const c = this.deshechos.pop(); if (c) { c.ejecutar(); this.hechos.push(c) } }
}
const carrito = new Carrito(); const h = new Historial()
h.correr(new Agregar(carrito, 'Rayuela')); h.correr(new Agregar(carrito, 'Ficciones')); console.log(carrito.items)
h.correr(new Vaciar(carrito)); console.log(carrito.items)
h.deshacer(); console.log('deshacer:', carrito.items)
h.deshacer(); console.log('deshacer:', carrito.items)
h.rehacer(); console.log('rehacer: ', carrito.items)
```

Salida:

```text
[ 'Rayuela', 'Ficciones' ]
[]
deshacer: [ 'Rayuela', 'Ficciones' ]
deshacer: [ 'Rayuela' ]
rehacer:  [ 'Rayuela', 'Ficciones' ]
```

Cada comando sabe hacerse y **deshacerse**. `Vaciar` guarda un respaldo del estado antes de actuar: ahí se combina con Memento. El historial no sabe qué hace cada comando: solo los apila.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Se quiere **parametrizar** objetos con operaciones | una llamada se vuelve un objeto que se pasa, se guarda y se cambia |
| Se quiere **encolar, programar o ejecutar a distancia** | un comando se puede serializar y enviar |
| Se necesita **deshacer** | un historial de comandos, con el estado previo |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| separa a quien invoca de quien ejecuta | una capa más entre emisores y receptores |
| comandos nuevos sin tocar el código cliente |  |
| deshacer y rehacer |  |
| ejecución diferida |  |
| comandos simples se combinan en uno complejo |  |

## Relación con otros patrones

- **Chain of Responsibility**, Command, **Mediator** y **Observer** son cuatro formas de conectar emisores y receptores.
- Con **Memento**: el comando ejecuta, el memento guarda el estado previo.
- **Strategy** se parece, pero describe distintas formas de hacer **lo mismo**; Command convierte **cualquier** operación en objeto.
- **Prototype** ayuda a guardar copias de comandos.
- **Visitor** es una versión potente de Command: opera sobre objetos de varias clases.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Interfaz | deshacer y rehacer; la paleta de comandos (`Ctrl + K`); atajos de teclado |
| React | la **acción** de un reductor: `{ type: 'agregada', id, texto }` describe qué pasó (*30-react-gestion-del-estado* (segundo cerebro)) |
| Sistemas | colas de trabajos, transacciones, migraciones de base con `up` y `down` |
| AYD2 | es el patrón que hace posible la táctica de usabilidad **deshacer** del SAIP (*14-patrones-gof-en-la-interfaz* (segundo cerebro)) |

---

## Notas relacionadas

- [[Patrones de comportamiento I]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Command y cuál es su idea central?
2. ¿Cuándo conviene usar Command y cuándo no?
3. ¿Qué costo o desventaja trae Command?
4. ¿Con qué otro patrón se relaciona o se confunde Command, y en qué se diferencian?
