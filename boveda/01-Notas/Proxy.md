---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Refactoring.Guru — Patrones estructurales (una página por patrón: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) Complementos: Gamma, Helm, Johnson y Vlissides — *Design Patterns* (GoF) · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/14-patrones-estructurales.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Proxy

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones de diseño]].

> El código de esta nota se ejecutó con Node 26 y pasó la revisión estricta de TypeScript 7.0 el 2026-10-01; las salidas son las reales.


*También llamado: sustituto (*surrogate* en GoF).*

> Permite proporcionar un sustituto o marcador de posición para otro objeto. Un proxy controla el acceso al objeto original, permitiéndote hacer algo antes o después de que la solicitud llegue al objeto original.

**El problema.** Un objeto pesado que se usa de vez en cuando. Crearlo siempre desperdicia recursos; crearlo tarde obliga a repetir el código de inicialización en cada cliente; y a veces la clase es de terceros.

**La solución.** Una clase proxy con **la misma interfaz** que el servicio. El cliente recibe el proxy creyendo que es el servicio; el proxy lo crea cuando hace falta, le delega y agrega lo suyo alrededor.

## Estructura

```mermaid
classDiagram
    class Catalogo {
      <<interface>>
      +buscar(q)
    }
    class CatalogoRemoto {
      +buscar(q)
    }
    class CatalogoProxy {
      -real CatalogoRemoto
      -cache Map
      +buscar(q)
    }
    Catalogo <|.. CatalogoRemoto
    Catalogo <|.. CatalogoProxy
    CatalogoProxy o--> CatalogoRemoto : controla
    Cliente ..> Catalogo
```

| Participante | Rol |
|---|---|
| **Interfaz de servicio** (`Catalogo`) | la que comparten servicio y proxy |
| **Servicio** (`CatalogoRemoto`) | la lógica real |
| **Proxy** | guarda la referencia, administra su ciclo de vida y actúa antes o después |
| **Cliente** | no distingue proxy de servicio |

## Implementación

```typescript
interface Catalogo { buscar(q: string): string }
class CatalogoRemoto implements Catalogo {
  llamadas = 0
  constructor() { console.log('  (conectando al servicio remoto: lento)') }
  buscar(q: string) { this.llamadas++; return `resultados de "${q}"` }
}
class CatalogoProxy implements Catalogo {              // misma interfaz que el servicio
  private real: CatalogoRemoto | null = null; private cache = new Map<string, string>(); private rol: string
  constructor(rol: string) { this.rol = rol }
  buscar(q: string) {
    if (this.rol !== 'cliente') throw new Error('Acceso denegado')            // protección
    const guardado = this.cache.get(q); if (guardado) return guardado + ' (caché)'   // caché
    if (!this.real) this.real = new CatalogoRemoto()                           // virtual: se crea al primer uso
    const r = this.real.buscar(q); this.cache.set(q, r); return r
  }
  get llamadasReales() { return this.real?.llamadas ?? 0 }
}
const p = new CatalogoProxy('cliente')
console.log('proxy creado, todavía sin conectar')
console.log(p.buscar('cortázar')); console.log(p.buscar('cortázar')); console.log('llamadas reales:', p.llamadasReales)
try { new CatalogoProxy('anónimo').buscar('x') } catch (e) { console.log((e as Error).message) }

// El Proxy nativo de JavaScript: interceptar el acceso a un objeto (base de la reactividad)
const estado = new Proxy({ total: 0 }, { set(obj, clave, valor) { console.log(`  [reactivo] ${String(clave)} = ${valor}`); return Reflect.set(obj, clave, valor) } })
estado.total = 3
```

Salida:

```text
proxy creado, todavía sin conectar
  (conectando al servicio remoto: lento)
resultados de "cortázar"
resultados de "cortázar" (caché)
llamadas reales: 1
Acceso denegado
  [reactivo] total = 3
```

El proxy del ejemplo combina tres tipos: **virtual** (no conecta hasta la primera búsqueda), de **caché** (la segunda búsqueda no llega al servicio: una sola llamada real) y de **protección** (rechaza al rol sin permiso). La última parte usa el `Proxy` nativo de JavaScript.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| **Proxy virtual**: inicialización diferida | un objeto pesado se crea recién cuando se usa |
| **Proxy de protección**: control de acceso | solo ciertos clientes pueden usar el servicio |
| **Proxy remoto** | el servicio está en otro servidor; el proxy maneja la red |
| **Proxy de registro** | guarda el historial de solicitudes |
| **Proxy de caché** | guarda resultados de solicitudes repetidas |
| **Referencia inteligente** | libera el objeto cuando nadie lo usa |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| controla al servicio sin que los clientes lo sepan | más clases |
| administra el ciclo de vida del servicio | la respuesta puede demorarse |
| funciona aunque el servicio no esté listo |  |
| proxies nuevos sin tocar servicio ni clientes |  |

## Relación con otros patrones

- **Adapter** da una interfaz distinta, Proxy la misma, **Decorator** una mejorada.
- **Decorator** y Proxy se construyen igual; cambia la intención: el proxy administra el objeto por su cuenta, al decorador lo compone el cliente.
- **Facade** también puede inicializar algo complejo, pero no comparte interfaz con lo que oculta.

## Dónde aparece

| Dónde | Ejemplo |
|---|---|
| JavaScript | el objeto `Proxy`, base de la reactividad de Vue |
| Interfaz | imágenes con carga diferida: un marcador ocupa el lugar hasta que se necesita |
| Red | la caché de peticiones; el *proxy* de desarrollo de Vite (*vite-configuracion-y-despliegue* (segundo cerebro)); el `proxy.ts` de Next.js |
| AYD2 | el proxy remoto es la base de **RPC** ([[Arquitectura de llamada y retorno]]): el cliente llama a un objeto local que representa al remoto. El **Circuit Breaker** es un proxy de protección que deja de llamar a un servicio que falla |

---

## Notas relacionadas

- [[Patrones estructurales]] — la familia y cómo distinguir sus patrones
- [[Patrones de diseño]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Proxy y cuál es su idea central?
2. ¿Cuándo conviene usar Proxy y cuándo no?
3. ¿Qué costo o desventaja trae Proxy?
4. ¿Con qué otro patrón se relaciona o se confunde Proxy, y en qué se diferencian?
