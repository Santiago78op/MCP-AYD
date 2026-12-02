---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones creacionales (una página por patrón: Factory Method, Abstract Factory, Singleton, Builder, Prototype) · SourceMaking — Object Pool Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/13-patrones-creacionales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Singleton

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: instancia única.*

> Permite asegurarnos de que una clase tenga una única instancia, a la vez que proporciona un punto de acceso global a dicha instancia.

**El problema.** Resuelve **dos** problemas a la vez: garantizar que exista una sola instancia de un recurso compartido (un constructor normal siempre devuelve un objeto nuevo), y dar un acceso global que, a diferencia de una variable global, nadie pueda sobrescribir.

**La solución.** Dos pasos: hacer **privado** el constructor, y exponer un método **estático** que crea la instancia la primera vez, la guarda en un campo estático y devuelve siempre esa.

## Estructura

```mermaid
classDiagram
    class Configuracion {
      -instancia Configuracion$
      -Configuracion()
      +obtener()$ Configuracion
      +get(k)
      +set(k, v)
    }
    Configuracion --> Configuracion : instancia
```

| Participante | Rol |
|---|---|
| **Singleton** (`Configuracion`) | oculta su constructor y expone `obtener()`, que devuelve siempre la misma instancia |

## Implementación

```typescript
class Configuracion {
  private static instancia: Configuracion | null = null
  private valores = new Map<string, string>()
  private constructor() { console.log('  (se construyó la configuración)') }
  static obtener(): Configuracion {
    if (!Configuracion.instancia) Configuracion.instancia = new Configuracion()    // inicialización diferida
    return Configuracion.instancia
  }
  set(k: string, v: string) { this.valores.set(k, v) }
  get(k: string) { return this.valores.get(k) }
}
const a = Configuracion.obtener(); a.set('tema', 'oscuro')
const b = Configuracion.obtener()
console.log(a === b, b.get('tema'))
// new Configuracion()  → error de compilación: el constructor es privado
```

Salida:

```text
  (se construyó la configuración)
true oscuro
```

El mensaje de construcción aparece **una sola vez** y las dos referencias son el mismo objeto. La instancia se crea recién al pedirla (inicialización diferida).

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Debe existir una sola instancia disponible para todos los clientes | un único objeto de base de datos o de configuración |
| Se necesita un control más estricto que el de una variable global | nada puede reemplazar la instancia guardada |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| certeza de una única instancia | **viola la responsabilidad única**: resuelve dos problemas |
| punto de acceso global | puede **enmascarar un mal diseño**: componentes que saben demasiado unos de otros |
| se inicializa solo cuando se pide | requiere cuidado con varios hilos |
|  | **dificulta las pruebas**: no se puede sustituir fácilmente por un doble |

## Relación con otros patrones

- Una **Facade** suele poder ser Singleton.
- **Flyweight** se parece, pero admite varias instancias y sus objetos son inmutables; el Singleton es uno solo y mutable.
- **Abstract Factory**, **Builder** y **Prototype** pueden implementarse como Singleton.
- Un **Object Pool** suele ser Singleton.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| El navegador | `window`, `document` |
| Estado global | el almacén (*store*) de una aplicación |
| JavaScript | un **módulo** ya es un singleton: se evalúa una vez y todos los que lo importan reciben lo mismo |

> [!warning] El más usado y el más criticado
> Es estado global con otro nombre. Antes de usarlo, probar **inyectar la dependencia**: pasar el objeto por parámetro o por contexto. Se obtiene la instancia compartida sin perder la posibilidad de reemplazarla en una prueba.

En AYD2, Singleton es el ejemplo de la "prueba de quitarlo": si se saca, solo se enteran las clases que lo usan, así que es patrón **de diseño** y no arquitectónico ([[Patrones arquitectónicos]]).

---

## Notas relacionadas

- [[Patrones creacionales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Singleton y cuál es su idea central?
2. ¿Cuándo conviene usar Singleton y cuándo no?
3. ¿Qué costo o desventaja trae Singleton?
4. ¿Con qué otro patrón se relaciona o se confunde Singleton, y en qué se diferencian?
