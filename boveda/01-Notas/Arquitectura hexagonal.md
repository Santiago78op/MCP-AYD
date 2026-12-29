---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Alistair Cockburn — Hexagonal (Ports and Adapters) Architecture, HaT Technical Report 2005.02, 4 de septiembre de 2005. Ejemplo real: proyecto Tiquetera (Software Avanzado, USAC, diciembre de 2026), ADR-01, ADR-04, ADR-06 y monolito/modulos/ordenes'
fecha: 2026-12-28
alias: "hexagonal, puertos y adaptadores, ports and adapters, arquitectura de puertos y adaptadores, hexagonal architecture"
---

# Arquitectura hexagonal

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-12-28; las salidas son las reales. Es una simulación mínima en memoria: muestra el mecanismo, no es una implementación de producción.

> *Puertos y adaptadores*: la lógica de la aplicación queda **adentro** y se comunica con el exterior por interfaces propias; cada tecnología se conecta desde **afuera** con un adaptador.

**El problema.** La lógica de negocio se filtra hacia la pantalla o hacia la base de datos. Entonces no se puede probar sin levantar todo, y cambiar de tecnología obliga a tocar las reglas. Cockburn ve un **solo** error en los dos lados: mezclar la lógica con la interacción externa.

**La solución.** Dejar de pensar en arriba y abajo y pensar en **adentro y afuera**. La aplicación define **puertos** (interfaces con un propósito) y no sabe quién está del otro lado.

## Cómo funciona

```mermaid
flowchart LR
    subgraph E["Afuera: adaptadores primarios"]
        G["gRPC o HTTP"]
        T["Prueba automática"]
    end
    subgraph H["Adentro: la aplicación"]
        PE(["Puerto de entrada"]) --> CU["Casos de uso"]
        CU --> DO["Dominio"]
        CU --> PS(["Puerto de salida"])
    end
    subgraph S["Afuera: adaptadores secundarios"]
        PG["PostgreSQL"]
        ME["En memoria"]
    end
    G --> PE
    T --> PE
    PG -. implementa .-> PS
    ME -. implementa .-> PS
```

| Elemento | Qué es |
|---|---|
| **Puerto de entrada** | lo que la aplicación ofrece |
| **Puerto de salida** | lo que la aplicación necesita, dicho en **sus** palabras |
| **Adaptador primario** (*driving*) | **inicia** la conversación: pantalla, API, prueba |
| **Adaptador secundario** (*driven*) | lo usa la aplicación: base, broker, otro servicio |

**La regla:** las dependencias de código apuntan **hacia adentro**. La base de datos depende del puerto, no al revés.

El hexágono no significa seis de nada. Cockburn lo eligió para tener lugar donde dibujar puertos y salir del dibujo de capas.

## Implementación

```typescript
// ---- ADENTRO: no importa nada de base de datos, HTTP ni Kafka ----
interface RepositorioAsientos { estado(id: string): string; guardar(id: string, estado: string): void }   // puerto de salida
interface ReservarAsiento { ejecutar(id: string): boolean }                                               // puerto de entrada
class ServicioReservas implements ReservarAsiento {
  private repo: RepositorioAsientos
  constructor(repo: RepositorioAsientos) { this.repo = repo }
  ejecutar(id: string): boolean {
    if (this.repo.estado(id) !== 'DISPONIBLE') return false   // la regla de negocio
    this.repo.guardar(id, 'RESERVADO'); return true
  }
}
// ---- AFUERA: adaptadores de salida (secundarios) ----
class RepoEnMemoria implements RepositorioAsientos {
  private datos = new Map<string, string>()
  estado(id: string) { return this.datos.get(id) ?? 'DISPONIBLE' }
  guardar(id: string, e: string) { this.datos.set(id, e) }
}
class RepoTexto implements RepositorioAsientos {              // otra tecnología detrás del mismo puerto
  contenido = '{}'
  estado(id: string): string { return JSON.parse(this.contenido)[id] ?? 'DISPONIBLE' }
  guardar(id: string, e: string) { this.contenido = JSON.stringify({ ...JSON.parse(this.contenido), [id]: e }) }
}
// ---- AFUERA: adaptadores de entrada (primarios) ----
const comoHttp = (caso: ReservarAsiento, ruta: string) => caso.ejecutar(ruta.split('/')[2] ?? '') ? 201 : 409
const comoConsola = (caso: ReservarAsiento, linea: string) => caso.ejecutar(linea.split(' ')[1] ?? '') ? 'listo' : 'ocupado'

for (const repo of [new RepoEnMemoria(), new RepoTexto()]) {
  const caso = new ServicioReservas(repo)
  console.log(repo.constructor.name.padEnd(14), 'HTTP:', comoHttp(caso, '/asientos/A1'), '| consola:', comoConsola(caso, 'reservar A1'))
}
```

Salida:

```text
RepoEnMemoria  HTTP: 201 | consola: ocupado
RepoTexto      HTTP: 201 | consola: ocupado
```

`ServicioReservas` no cambió una línea y funcionó con dos entradas y dos almacenamientos.

> [!warning] Dos trampas
> - **El puerto que delata su tecnología.** Un método `ejecutarSQL(consulta)` es una interfaz, pero no un puerto: el SQL ya entró. Un puerto dice `guardar(reserva)`.
> - **Creer que las carpetas alcanzan.** Si nada impide que el dominio importe el framework, alguien lo va a hacer. Conviene que lo impida el compilador.

## Hexagonal y capas

La clase dio [[Arquitectura en capas]]; esta es la comparación (análisis propio):

| | Capas (3 capas clásicas) | Hexagonal |
|---|---|---|
| Eje | arriba y abajo | adentro y afuera |
| La lógica depende de | la capa de datos | nadie: los datos dependen de ella |
| La base de datos es | el fundamento | un adaptador más, igual que la pantalla |
| Probar la lógica sin base | hay que simular la capa de abajo | es el objetivo del patrón |
| Costo | menor | más interfaces y conversiones |

No se excluyen: adentro de la aplicación suele haber capas (casos de uso y dominio).

## Cuándo usarla y cuándo no

| Usarla | No usarla |
|---|---|
| hay reglas de negocio que vale la pena probar solas | es un CRUD: los puertos solo repetirían las tablas |
| varias entradas o varias tecnologías de salida | es un prototipo que se va a tirar |
| se espera cambiar o extraer partes | una sola persona y poco código |

## Consecuencias

| Ventajas | Costos |
|---|---|
| pruebas rápidas, sin base ni red | más archivos: interfaz, adaptador y conversión |
| cambiar de tecnología toca un adaptador | hay que convertir entre el modelo interno y el externo |
| se puede empezar sin decidir la base | cuesta explicarla a quien viene de capas |

## En la práctica: la Tiquetera

- **Monolito modular hexagonal** en Java (ADR-01). Cada módulo son tres artefactos de Maven: dominio (solo el JDK), aplicación (define los puertos) y adaptadores (Spring, gRPC, PostgreSQL, Kafka).
- **La regla la hace cumplir Maven:** si alguien importa Spring desde el dominio, no compila, porque esa dependencia no existe ahí.
- El puerto `PuertoInventario` de Órdenes está escrito en palabras del negocio:

```java
public interface PuertoInventario {
    ReservaVigente consultar(UUID reservaId);
    boolean confirmar(UUID reservaId);
    void liberar(UUID reservaId);
    // ... record ReservaVigente
}
```

- **Dónde rindió:** al extraer Inventario a un servicio en Go, la llamada en proceso se cambió por un cliente gRPC detrás de ese puerto (ADR-04 y ADR-06).
- **Costo declarado en el ADR:** más archivos `pom.xml`, y los casos de uso no pueden usar `@Transactional`; piden un puerto `Transacciones`.

## Con qué se relaciona

Cockburn la presenta como patrón. Por su impacto se ubica como arquitectónico: decide la dirección de las dependencias de **toda** la aplicación.

| Se relaciona con | Cómo |
|---|---|
| [[Adapter]] | cada adaptador es uno; la hexagonal los organiza |
| [[Data Access Object (DAO)]] | puede ser el adaptador de salida hacia la base |
| [[Interfaces de componentes]] | un puerto de entrada se dibuja como interfaz provista; uno de salida, como requerida |
| [[Strategy]] | cambiar de adaptador es cambiar de estrategia al arrancar |
| [[Strangler Fig]] | facilita extraer piezas |
| [[Arquitectura de microservicios]] | es independiente: cada servicio puede ser hexagonal por dentro, y un monolito también |

---

## Notas relacionadas

- [[Patrones arquitectónicos III]] — la familia y cómo distinguir sus patrones
- [[Arquitectura en capas]] — el estilo que dio la clase
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué es un puerto y qué es un adaptador?
2. ¿Hacia dónde apuntan las dependencias de código y por qué importa?
3. ¿Qué diferencia a un adaptador primario de uno secundario?
4. ¿Por qué `ejecutarSQL(consulta)` no es un buen puerto?
5. Compará hexagonal con tres capas.
