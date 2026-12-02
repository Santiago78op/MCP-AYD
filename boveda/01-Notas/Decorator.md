---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones estructurales (una página por patrón: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/14-patrones-estructurales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Decorator

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: decorador, envoltorio (*wrapper*).*

> Permite añadir funcionalidades a objetos colocando estos objetos dentro de objetos encapsuladores especiales que contienen estas funcionalidades.

**El problema.** Una librería de notificaciones por correo a la que piden SMS, Facebook y Slack, y además combinaciones. Una subclase por combinación es una **explosión combinatoria**.

**La solución.** Cambiar herencia por composición. Un **envoltorio** implementa la misma interfaz que el objeto que envuelve, le delega el trabajo y hace algo antes o después. Como la interfaz es la misma, los envoltorios se **apilan**.

## Estructura

```mermaid
classDiagram
    class FuenteDatos {
      <<interface>>
      +leer()
    }
    class Archivo {
      +leer()
    }
    class Decorador {
      <<abstract>>
      #envuelto FuenteDatos
      +leer()
    }
    FuenteDatos <|.. Archivo
    FuenteDatos <|.. Decorador
    Decorador o--> FuenteDatos : envuelve
    Decorador <|-- Cifrado
    Decorador <|-- Comprimido
    Decorador <|-- ConRegistro
```

| Participante | Rol |
|---|---|
| **Componente** (`FuenteDatos`) | interfaz común a envoltorios y envueltos |
| **Componente concreto** (`Archivo`) | el comportamiento básico |
| **Decoradora base** | guarda la referencia al envuelto y delega |
| **Decoradores concretos** | agregan comportamiento antes o después de delegar |
| **Cliente** | arma las capas |

## Implementación

```typescript
interface FuenteDatos { leer(): string }
class Archivo implements FuenteDatos { leer() { return 'datos' } }
abstract class Decorador implements FuenteDatos {
  protected envuelto: FuenteDatos
  constructor(envuelto: FuenteDatos) { this.envuelto = envuelto }
  leer() { return this.envuelto.leer() }
}
class Cifrado extends Decorador { leer() { return `cifrado(${super.leer()})` } }
class Comprimido extends Decorador { leer() { return `comprimido(${super.leer()})` } }
class ConRegistro extends Decorador { leer() { const r = super.leer(); console.log(`  [log] se leyó ${r.length} caracteres`); return r } }

console.log(new Archivo().leer())
console.log(new Cifrado(new Comprimido(new Archivo())).leer())
console.log(new Comprimido(new Cifrado(new Archivo())).leer())           // el orden importa
console.log(new ConRegistro(new Cifrado(new Archivo())).leer())

// La versión funcional, habitual en JS: una función que envuelve a otra
const conTiempo = <A extends unknown[], R>(f: (...a: A) => R) => (...a: A): R => { const r = f(...a); console.log('  [tiempo] medido'); return r }
console.log(conTiempo((x: number) => x * 2)(21))
```

Salida:

```text
datos
cifrado(comprimido(datos))
comprimido(cifrado(datos))
  [log] se leyó 14 caracteres
cifrado(datos)
  [tiempo] medido
42
```

Las dos líneas del medio muestran que **el orden importa**: cifrar lo comprimido no es lo mismo que comprimir lo cifrado. La última parte es la forma funcional, la más común en JavaScript.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Hay que agregar responsabilidades en ejecución sin romper el código que usa el objeto | capas que se ponen y se quitan |
| Extender por herencia es incómodo o imposible | por ejemplo, una clase marcada como final |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| extiende sin crear subclases | difícil quitar un envoltorio del medio de la pila |
| responsabilidades que se agregan y quitan en ejecución | el comportamiento puede depender del orden |
| se combinan varios comportamientos | el código que arma las capas queda feo |
| divide una clase grande en piezas chicas |  |

## Relación con otros patrones

- **Adapter** cambia la interfaz; Decorator la conserva.
- **Proxy** tiene la misma estructura, pero suele administrar el ciclo de vida del objeto; al decorador lo arma el cliente.
- **Chain of Responsibility** también encadena, pero un eslabón puede cortar el paso.
- **Composite** tiene muchos hijos; Decorator, uno.
- Decorator cambia la **piel** de un objeto; **Strategy** cambia sus **entrañas**.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| React | componentes de orden superior: `conSesion(Componente)` |
| Servidores | middlewares que envuelven a un manejador |
| JavaScript | funciones que envuelven funciones: `debounce`, `memoize`, medición de tiempo |
| Python | la sintaxis `@decorador` |
| Flujos de datos | compresión y cifrado apilados sobre un archivo |

---

## Notas relacionadas

- [[Patrones estructurales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Decorator y cuál es su idea central?
2. ¿Cuándo conviene usar Decorator y cuándo no?
3. ¿Qué costo o desventaja trae Decorator?
4. ¿Con qué otro patrón se relaciona o se confunde Decorator, y en qué se diferencian?
