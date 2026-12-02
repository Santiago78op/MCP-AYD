---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones de comportamiento (una página por patrón: Iterator, Command, Observer, Template Method, Strategy, Chain of Responsibility) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes y Práctica 1 de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/15-patrones-de-comportamiento-i.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Template Method

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: método plantilla.*

> Define el esqueleto de un algoritmo en la superclase pero permite que las subclases sobrescriban pasos del algoritmo sin cambiar su estructura.

**El problema.** Una aplicación de minería de datos procesa DOC, CSV y PDF con tres clases casi idénticas: abrir, extraer, analizar, informar. Solo cambia cómo se lee cada formato, pero el código está triplicado.

**La solución.** Partir el algoritmo en **pasos**, cada uno un método, y poner en la clase base un **método plantilla** que los llama en orden. Las subclases redefinen pasos, nunca el orden.

## Estructura

```mermaid
classDiagram
    class Exportador {
      <<abstract>>
      +exportar(datos)
      #fila(celdas)*
      #encabezado()
      #pie()
      #antesDeEntregar(salida)
    }
    Exportador <|-- ExportadorCsv
    Exportador <|-- ExportadorHtml
    ExportadorCsv <|-- ExportadorCsvMayusculas
```

| Participante | Rol |
|---|---|
| **Clase abstracta** (`Exportador`) | declara los pasos y el método plantilla que fija el orden |
| **Clases concretas** | redefinen pasos; **no** el método plantilla |

## Implementación

```typescript
abstract class Exportador {
  exportar(datos: string[][]): string {              // el método plantilla: fija el orden
    const partes = [this.encabezado(), ...datos.map(f => this.fila(f)), this.pie()]
    return this.antesDeEntregar(partes.filter(p => p !== '').join('\n'))
  }
  protected abstract fila(celdas: string[]): string  // paso obligatorio
  protected encabezado(): string { return '' }       // paso opcional con valor por defecto
  protected pie(): string { return '' }
  protected antesDeEntregar(salida: string): string { return salida }   // gancho
}
class ExportadorCsv extends Exportador { protected fila(c: string[]) { return c.join(',') } }
class ExportadorHtml extends Exportador {
  protected encabezado() { return '<table>' }
  protected fila(c: string[]) { return `  <tr>${c.map(x => `<td>${x}</td>`).join('')}</tr>` }
  protected pie() { return '</table>' }
}
class ExportadorCsvMayusculas extends ExportadorCsv { protected antesDeEntregar(s: string) { return s.toUpperCase() } }
const datos = [['Rayuela', '120'], ['Ficciones', '95']]
console.log(new ExportadorCsv().exportar(datos)); console.log(new ExportadorHtml().exportar(datos)); console.log(new ExportadorCsvMayusculas().exportar(datos))
```

Salida:

```text
Rayuela,120
Ficciones,95
<table>
  <tr><td>Rayuela</td><td>120</td></tr>
  <tr><td>Ficciones</td><td>95</td></tr>
</table>
RAYUELA,120
FICCIONES,95
```

Tres tipos de paso en el ejemplo: **abstracto** (`fila`: toda subclase lo define), **opcional** con valor por defecto (`encabezado`, `pie`) y **gancho** (`antesDeEntregar`: vacío, para engancharse sin obligación).

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Se quiere permitir que se extiendan solo ciertos pasos de un algoritmo | no su estructura |
| Varias clases tienen algoritmos casi iguales con diferencias menores | lo común sube a la superclase |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| los clientes redefinen solo partes; el resto queda protegido | el esqueleto puede limitar a algunos clientes |
| el código duplicado sube a la superclase | se puede violar el **principio de sustitución de Liskov** al anular un paso por defecto |
|  | cuantos más pasos, más difícil de mantener |

## Relación con otros patrones

- **Factory Method** es una especialización de Template Method, y suele ser uno de sus pasos.
- **Strategy** resuelve lo mismo con **composición**: Template Method varía partes por herencia, a nivel de clase y de forma estática; Strategy cambia el algoritmo entero en ejecución.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| Frameworks | el **ciclo de vida** de un componente: el framework fija el orden y uno llena los pasos |
| Interfaz | un layout con huecos (`children`, *slots*): la estructura es fija, el contenido varía (*07-atomic-design* (segundo cerebro)) |
| Pruebas | `beforeEach` → prueba → `afterEach` |
| **Tu Práctica 1 de AYD2** | la clase base `EstadoReserva` usa la misma idea: define el comportamiento por defecto de las cinco operaciones (rechazar) y cada estado redefine solo las legales |

Es la **inversión de control**: "no nos llames, nosotros te llamamos".

---

## Notas relacionadas

- [[Patrones de comportamiento I]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Template Method y cuál es su idea central?
2. ¿Cuándo conviene usar Template Method y cuándo no?
3. ¿Qué costo o desventaja trae Template Method?
4. ¿Con qué otro patrón se relaciona o se confunde Template Method, y en qué se diferencian?
