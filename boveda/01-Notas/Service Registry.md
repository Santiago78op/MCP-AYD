---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Service Registry

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.


> Un servidor centralizado donde los servicios se registran automáticamente al iniciarse, lo que permite conocer la ubicación (IP y puerto) de cada servicio disponible.

*Fuente de la definición: Blancarte. microservices.io: "una base de datos de servicios, sus instancias y sus ubicaciones".*

**El problema.** Con direcciones escritas en archivos de configuración hay que saber a mano dónde vive cada servicio, actualizar el balanceador con cada instancia nueva, y no se puede escalar automáticamente.

**La solución.** Cada instancia se **registra sola** al arrancar con su IP, su puerto y el identificador del servicio, y después manda **latidos** (*heartbeat*) para decir que sigue viva. Si dejan de llegar, el registro la da de baja.

## Cómo funciona

```mermaid
sequenceDiagram
    participant I as Instancia de pagos
    participant R as Service Registry
    I->>R: registrar(pagos, 10.0.0.5, 8080)
    loop cada pocos segundos
        I->>R: latido
    end
    Note over I: la instancia muere
    Note over R: sin latidos: la da de baja
```

| Participante | Rol |
|---|---|
| **Registro** | catálogo vivo de instancias |
| **Instancia** | se registra y envía latidos |
| **Chequeo de salud** | latidos o consultas periódicas |

## Implementación

```typescript
interface Instancia { servicio: string; host: string; puerto: number; ultimoLatido: number }
let ahora = 0                                         // reloj simulado, en segundos
class ServiceRegistry {
  private instancias = new Map<string, Instancia>(); private ttl: number
  constructor(ttl: number) { this.ttl = ttl }
  registrar(servicio: string, host: string, puerto: number) { this.instancias.set(`${host}:${puerto}`, { servicio, host, puerto, ultimoLatido: ahora }) }
  latido(host: string, puerto: number) { const i = this.instancias.get(`${host}:${puerto}`); if (i) i.ultimoLatido = ahora }
  darDeBaja(host: string, puerto: number) { this.instancias.delete(`${host}:${puerto}`) }
  disponibles(servicio: string) { return [...this.instancias.values()].filter(i => i.servicio === servicio && ahora - i.ultimoLatido <= this.ttl) }
}
class ClienteConDescubrimiento {                      // descubrimiento del lado del cliente + balanceo
  private turno = 0; private registro: ServiceRegistry
  constructor(registro: ServiceRegistry) { this.registro = registro }
  resolver(servicio: string): string {
    const vivas = this.registro.disponibles(servicio)
    if (vivas.length === 0) throw new Error(`No hay instancias de '${servicio}'`)
    const i = vivas[this.turno++ % vivas.length]; return `${i.host}:${i.puerto}`
  }
}
const registro = new ServiceRegistry(30)
registro.registrar('pagos', '10.0.0.5', 8080); registro.registrar('pagos', '10.0.0.6', 8080); registro.registrar('pagos', '10.0.0.9', 8080)
const cliente = new ClienteConDescubrimiento(registro)
console.log('t=0  ', [1, 2, 3, 4].map(() => cliente.resolver('pagos')).join('  '))
ahora = 20; registro.latido('10.0.0.5', 8080); registro.latido('10.0.0.6', 8080)        // .9 dejó de latir
ahora = 40
console.log('t=40 ', registro.disponibles('pagos').map(i => i.host).join(', '), '← 10.0.0.9 salió sin que nadie lo borrara')
registro.registrar('pagos', '10.0.0.12', 8080)                                           // escala: instancia nueva
console.log('t=40 ', [1, 2, 3].map(() => cliente.resolver('pagos')).join('  '))
try { cliente.resolver('envios') } catch (e) { console.log((e as Error).message) }
```

Salida:

```text
t=0   10.0.0.5:8080  10.0.0.6:8080  10.0.0.9:8080  10.0.0.5:8080
t=40  10.0.0.5, 10.0.0.6 ← 10.0.0.9 salió sin que nadie lo borrara
t=40  10.0.0.6:8080  10.0.0.12:8080  10.0.0.5:8080
No hay instancias de 'envios'
```

El código cubre este patrón y el siguiente. A los 40 segundos, la instancia `10.0.0.9` **desapareció del registro sin que nadie la borrara**: dejó de latir. Y una instancia nueva entró en rotación apenas se registró.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Arquitectura de microservicios | las instancias cambian todo el tiempo |
| Aplicaciones nativas de la nube con escalado automático | las IP son dinámicas |
| Se quiere detectar fallas automáticamente | el latido que falta es la señal |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| los servicios se encuentran sin configuración manual | es un componente más que instalar, configurar y operar |
| escalado sin intervención | debe ser **altamente disponible**: si cae, nadie encuentra a nadie |
| detecta instancias caídas |  |

## Por qué es arquitectónico y con qué se implementa

Todos los servicios dependen de él para encontrarse: es infraestructura compartida, no un detalle interno.

Ejemplos que cita microservices.io: Netflix Eureka, Consul, Apache Zookeeper, etcd; y registros implícitos en la plataforma, como Kubernetes.

| Se implementa con | Dónde |
|---|---|
| **Observer** | los clientes se enteran de altas y bajas |
| **Singleton** (a escala de sistema) | un registro lógico único, replicado |

---

## Notas relacionadas

- [[Patrones arquitectónicos II]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Service Registry y cómo funciona?
2. ¿Por qué Service Registry es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Service Registry y qué costo trae?
