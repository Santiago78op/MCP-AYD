---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (Mediator, Memento, State, Visitor) · SourceMaking — Interpreter · SourceMaking — Null Object Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/16-patrones-de-comportamiento-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Mediator

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: mediador, intermediario, controlador.*

> Permite reducir las dependencias caóticas entre objetos. El patrón restringe las comunicaciones directas entre los objetos, forzándolos a colaborar únicamente a través de un objeto mediador.

**El problema.** Un diálogo con campos, casillas y botones. Marcar una casilla muestra un campo; el botón de enviar depende de todos. Si cada control conoce a los demás, ninguno se puede reutilizar en otro formulario.

**La solución.** Cortar toda comunicación directa. Los componentes solo le avisan a un **mediador** que algo pasó; el mediador decide qué hacen los demás. El diálogo mismo suele ser el mediador.

## Estructura

```mermaid
classDiagram
    class Mediador {
      <<interface>>
      +notificar(origen, evento)
    }
    class FormularioEnvio {
      +direccion
      +regalo
      +mensaje
      +enviar
      +notificar()
    }
    Mediador <|.. FormularioEnvio
    FormularioEnvio *--> Campo
    FormularioEnvio *--> Casilla
    FormularioEnvio *--> Boton
    Campo ..> Mediador : avisa
    Casilla ..> Mediador : avisa
```

| Participante | Rol |
|---|---|
| **Componentes** (`Campo`, `Casilla`, `Boton`) | tienen su lógica y una referencia al mediador; no se conocen entre sí |
| **Interfaz mediadora** | normalmente un único método de notificación |
| **Mediador concreto** (`FormularioEnvio`) | conoce a todos y encapsula las relaciones |

## Implementación

```typescript
interface Mediador { notificar(origen: string, evento: string): void }
class Campo {
  valor = ''; visible = true; nombre: string; private mediador: Mediador
  constructor(nombre: string, mediador: Mediador) { this.nombre = nombre; this.mediador = mediador }
  escribir(v: string) { this.valor = v; this.mediador.notificar(this.nombre, 'cambio') }      // solo le habla al mediador
}
class Casilla {
  marcada = false; nombre: string; private mediador: Mediador
  constructor(nombre: string, mediador: Mediador) { this.nombre = nombre; this.mediador = mediador }
  alternar() { this.marcada = !this.marcada; this.mediador.notificar(this.nombre, 'cambio') }
}
class Boton { habilitado = false }
class FormularioEnvio implements Mediador {            // todas las reglas entre controles viven acá
  readonly direccion = new Campo('direccion', this); readonly regalo = new Casilla('regalo', this)
  readonly mensaje = new Campo('mensaje', this); readonly enviar = new Boton()
  constructor() { this.mensaje.visible = false }
  notificar(origen: string) {
    if (origen === 'regalo') this.mensaje.visible = this.regalo.marcada
    this.enviar.habilitado = this.direccion.valor.length > 3 && (!this.regalo.marcada || this.mensaje.valor.length > 0)
  }
  estado() { return `mensaje visible: ${this.mensaje.visible} | enviar habilitado: ${this.enviar.habilitado}` }
}
const f = new FormularioEnvio(); console.log(f.estado())
f.direccion.escribir('Zona 10'); console.log(f.estado())
f.regalo.alternar(); console.log(f.estado())
f.mensaje.escribir('Feliz cumpleaños'); console.log(f.estado())
```

Salida:

```text
mensaje visible: false | enviar habilitado: false
mensaje visible: false | enviar habilitado: true
mensaje visible: true | enviar habilitado: false
mensaje visible: true | enviar habilitado: true
```

Las dos reglas del formulario (el mensaje aparece si es regalo; se puede enviar si hay dirección y, siendo regalo, mensaje) viven **en un solo método**. `Campo` y `Casilla` sirven en cualquier otro formulario.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Cuesta cambiar unas clases porque están muy acopladas a otras | las relaciones se sacan a una clase aparte |
| Un componente no se puede reutilizar porque depende demasiado de otros | pasa a depender solo del mediador |
| Se están creando montones de subclases solo para variar un comportamiento básico según el contexto | se cambia de mediador en vez de heredar |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| las comunicaciones quedan en un solo lugar | el mediador puede crecer hasta ser un **objeto todopoderoso** |
| mediadores nuevos sin tocar los componentes |  |
| menos acoplamiento entre componentes |  |
| los componentes se reutilizan |  |

## Relación con otros patrones

- **Facade** también pone un objeto delante de varios, pero el subsistema no conoce a la fachada y la comunicación va en un solo sentido; los componentes sí conocen al mediador y le hablan.
- Con **Observer**: el mediador puede implementarse como notificador al que los componentes se suscriben. La intención difiere: Mediator elimina dependencias mutuas, Observer crea conexiones dinámicas de un solo sentido.
- Es una de las cuatro formas de conectar emisores y receptores, con **Chain of Responsibility**, **Command** y Observer.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Formularios | el componente formulario que coordina a sus campos |
| React | **subir el estado** al padre común: el padre es el mediador de sus hijos (*30-react-gestion-del-estado* (segundo cerebro)) |
| Interfaz | un bus de eventos; el controlador de una pantalla |
| AYD2 | el **controlador** de MVC media entre vista y modelo ([[Arquitectura de llamada y retorno]]). A escala de sistema, un bus de mensajes o un orquestador cumplen el mismo papel |

---

## Notas relacionadas

- [[Patrones de comportamiento II]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Mediator y cuál es su idea central?
2. ¿Cuándo conviene usar Mediator y cuándo no?
3. ¿Qué costo o desventaja trae Mediator?
4. ¿Con qué otro patrón se relaciona o se confunde Mediator, y en qué se diferencian?
