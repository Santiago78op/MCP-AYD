---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (Mediator, Memento, State, Visitor) · SourceMaking — Interpreter · SourceMaking — Null Object Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/16-patrones-de-comportamiento-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Null Object

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: objeto nulo.* No está en GoF: lo describió Bobby Woolf y lo agrega la lista del curso.

> Encapsula la ausencia de un objeto con un sustituto que ofrece el comportamiento por defecto de "no hacer nada".

**El problema.** Un colaborador que a veces no existe obliga a preguntar `if (x !== null)` antes de cada uso. Los chequeos se multiplican y olvidarse de uno es un error en ejecución.

**La solución.** Una clase que implementa **la misma interfaz** que el objeto real, con métodos que no hacen nada o devuelven valores neutros. El cliente la usa sin distinguirla.

## Estructura

```mermaid
classDiagram
    class Registro {
      <<interface>>
      +info(m)
    }
    class RegistroConsola {
      +info(m)
    }
    class RegistroNulo {
      +info(m)
    }
    Registro <|.. RegistroConsola
    Registro <|.. RegistroNulo
    ServicioPedidos o--> Registro
```

| Participante | Rol |
|---|---|
| **Objeto abstracto** (`Registro`) | la interfaz del colaborador |
| **Objeto real** (`RegistroConsola`) | el comportamiento útil |
| **Objeto nulo** (`RegistroNulo`) | misma interfaz; no hace nada |
| **Cliente** | no pregunta cuál le tocó |

## Implementación

```typescript
interface Registro { info(m: string): void }
class RegistroConsola implements Registro { info(m: string) { console.log(`  [info] ${m}`) } }
class RegistroNulo implements Registro { info() { /* no hace nada, a propósito */ } }

class ServicioPedidos {
  private registro: Registro
  constructor(registro: Registro = new RegistroNulo()) { this.registro = registro }
  crear(id: number) { this.registro.info(`pedido ${id} creado`); return id }       // sin "if (registro)"
}
console.log(new ServicioPedidos(new RegistroConsola()).crear(1))
console.log(new ServicioPedidos().crear(2))

interface Cliente { nombre: string; descuento(): number; esInvitado: boolean }
const INVITADO: Cliente = { nombre: 'Invitado', descuento: () => 0, esInvitado: true }
const clientes = new Map<number, Cliente>([[1, { nombre: 'Ana', descuento: () => 0.1, esInvitado: false }]])
const buscar = (id: number): Cliente => clientes.get(id) ?? INVITADO
for (const id of [1, 99]) { const c = buscar(id); console.log(`${c.nombre}: paga ${100 * (1 - c.descuento())}`) }
```

Salida:

```text
  [info] pedido 1 creado
1
2
Ana: paga 90
Invitado: paga 100
```

`ServicioPedidos` no tiene ni un `if` sobre el registro. En la segunda parte, el cliente inexistente se reemplaza por un **invitado** con descuento cero: el cálculo funciona igual para los dos.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Un objeto requiere un colaborador que a veces no debe hacer nada | registro apagado, usuario sin sesión |
| Se quiere sacar del cliente el manejo de la ausencia | un solo lugar decide qué significa "nada" |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| elimina chequeos repetidos de `null` | puede **esconder errores**: algo que debía existir falta y nadie se entera |
| el cliente trata igual lo real y lo ausente | una clase más por interfaz |
| el comportamiento por defecto queda definido una vez |  |

## Relación con otros patrones

- Es un caso particular de **Strategy** (la estrategia de no hacer nada) y de **State** (el estado sin comportamiento).
- No es un **Proxy**: no controla el acceso a un objeto real, lo **reemplaza**.
- Suele ser **Singleton**: no tiene estado, una instancia alcanza.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Interfaz | un **usuario invitado**; un **estado vacío** con contenido por defecto en vez de un hueco |
| React | devolver `null` desde un componente: "no pintar nada" es un resultado válido; props con valor por defecto |
| JavaScript | funciones vacías por defecto: `onCambio = () => {}` |
| Registro | un registrador que descarta todo, para pruebas |

En TypeScript, `?.` y `??` resuelven los casos simples sin patrón (*36-typescript-patrones-y-errores* (segundo cerebro)). El objeto nulo conviene cuando la ausencia tiene **comportamiento**, no solo un valor.

---

## Notas relacionadas

- [[Patrones de comportamiento II]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Null Object y cuál es su idea central?
2. ¿Cuándo conviene usar Null Object y cuándo no?
3. ¿Qué costo o desventaja trae Null Object?
4. ¿Con qué otro patrón se relaciona o se confunde Null Object, y en qué se diferencian?
