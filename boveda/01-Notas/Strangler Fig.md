---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Martin Fowler — Strangler Fig (nombre original Strangler Application; versión de agosto de 2024) · Chris Richardson — microservices.io (Strangler application). Ejemplo real: proyecto Tiquetera (Software Avanzado, USAC, diciembre de 2026), ADR-04, ADR-06, ADR-07, ADR-13 y docs/documento-tecnico.md'
fecha: 2026-12-28
alias: "strangler, strangler fig application, strangler application, higuera estranguladora, patrón estrangulador, migración gradual, migración de monolito a microservicios, expandir migrar contraer"
---

# Strangler Fig

> [!note] Complemento — no es material de clase
> Redactada por un agente el 2026-12-28 con las fuentes externas del frontmatter; las citas entre comillas son traducción propia. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-12-28; las salidas son las reales. Es una simulación mínima en memoria: muestra el mecanismo, no es una implementación de producción.

> Reemplazar un sistema viejo **de a poco**: lo nuevo crece alrededor, se queda con una función a la vez, y lo viejo se apaga cuando ya no le queda trabajo.

El nombre es de Martin Fowler, por las higueras que vio en Australia en 2001: germinan sobre un árbol, crecen a su alrededor y, cuando el árbol muere, quedan con su forma.

**El problema.** Reescribir todo y cambiar de golpe tarda mucho, el negocio no puede esperar, y nadie recuerda con exactitud qué hacía el sistema viejo. Si el día del cambio algo sale mal, falla **todo**.

**La solución.** Poner una **fachada** delante. Al principio manda todo al sistema viejo. Se construye una pieza nueva, se mueve su ruta, se observa. Si falla, se devuelve la ruta.

## Cómo funciona

```mermaid
flowchart LR
    C["Cliente<br/>no cambia"] --> F["Fachada<br/>tabla de rutas"]
    F -->|lo ya migrado| N["Servicio nuevo"]
    F -->|todo lo demás| M["Monolito"]
    N --> BN[("Base propia")]
    M --> BM[("Base del monolito")]
    M -. llamada interna .-> N
```

| Paso | Qué pasa |
|---|---|
| **1. Interponer** | la fachada recibe todo y lo pasa al sistema viejo |
| **2. Extraer** | se construye la pieza nueva con el mismo contrato |
| **3. Desviar** | se mueve su ruta; volver atrás es otro cambio de ruta |
| **4. Retirar** | se borra el código y los datos viejos de esa pieza |

Se repite por cada pieza.

## Implementación

```typescript
type Destino = 'monolito' | 'inventario'
const servicios: Record<Destino, (m: string) => string> = {
  monolito: m => `monolito atiende ${m}`,
  inventario: m => `servicio nuevo atiende ${m}`,
}
let rutas = new Map<string, Destino>()                        // lo que no está aquí va al monolito
const fachada = (metodo: string) => servicios[rutas.get(metodo) ?? 'monolito'](metodo)
const probar = (paso: string) => console.log(`${paso}\n  ${fachada('ReservarAsiento')}\n  ${fachada('CrearOrden')}`)
probar('1. la fachada delante, todo sigue igual')
const anterior = rutas
rutas = new Map<string, Destino>().set('ReservarAsiento', 'inventario')
probar('2. se mueve un método')
rutas = anterior
probar('3. algo salió mal: se devuelve la ruta')
```

Salida:

```text
1. la fachada delante, todo sigue igual
  monolito atiende ReservarAsiento
  monolito atiende CrearOrden
2. se mueve un método
  servicio nuevo atiende ReservarAsiento
  monolito atiende CrearOrden
3. algo salió mal: se devuelve la ruta
  monolito atiende ReservarAsiento
  monolito atiende CrearOrden
```

El cliente llamó igual en los tres pasos. Lo único que cambió fue la tabla de rutas.

> [!warning] La trampa: mover el código y dejar los datos
> Si el servicio nuevo sigue leyendo las tablas del monolito, no se separó nada: cambió de lugar el acoplamiento. La migración de datos es la parte difícil. La forma usual es **expandir → migrar → contraer**: crear lo nuevo al lado, copiar y cambiar, y borrar lo viejo **solo al final**.

## Cuándo usarlo y cuándo no

| Usarlo | No usarlo |
|---|---|
| el sistema está en uso y no puede detenerse | es chico y reescribirlo toma pocos días |
| se puede interceptar la entrada (HTTP, gRPC, mensajes) | no hay dónde poner la fachada |
| hay módulos separables | todo depende de todo: primero hay que ordenar el monolito |

**Qué extraer primero:** lo que más gana con separarse y menos cuesta separar.

## Consecuencias

| Ventajas | Costos |
|---|---|
| riesgo repartido en pasos chicos y reversibles | conviven dos sistemas, a veces durante meses |
| valor desde la primera pieza | hay que construir **arquitectura de transición** que después se tira |
| se aprende antes de tocar lo más delicado | la fachada es un punto crítico más |
|  | si se abandona a la mitad, quedan dos sistemas para siempre |

Fowler responde a la objeción del código que se tira: el menor riesgo y el valor temprano pagan ese costo.

## En la práctica: la Tiquetera

Pasó de un monolito modular en Java a monolito más dos servicios.

| Decisión | Cómo se hizo | Fuente |
|---|---|---|
| Qué extraer | Inventario (recibe las ráfagas) y Pagos (ya hablaba solo por Kafka) | ADR-04, reemplazado por ADR-06 |
| Fachada | Envoy; las rutas son valores de Helm, **método por método** | documento técnico |
| Contratos | los mismos `.proto`: el cliente no cambia | ADR-06 |
| Datos | una base y un usuario por servicio; el monolito no tiene credenciales para las ajenas | ADR-07 |
| Volver atrás | `helm rollback` devuelve las rutas al monolito v1, con sus tablas intactas | ADR-07 |

```yaml
# Fragmento de los valores de la fachada; todo lo demás va al monolito
rutas:
  - metodo: /tiquetera.inventario.v1.InventarioService/ReservarAsiento
    destino: inventario
  - metodo: /tiquetera.pagos.v1.PagosService/ConsultarPago
    destino: pagos
```

- **No hubo doble escritura**: se eligió una ventana corta sin escrituras para copiar los datos. Es más simple, a cambio de una pausa breve.
- Ayudó que el monolito ya fuera [[Arquitectura hexagonal]]: extraer fue mover un módulo y cambiar un adaptador en proceso por un cliente gRPC.

## Por qué es arquitectónico y con qué se relaciona

Atiende **un** aspecto (cómo pasar de una arquitectura a otra), pero determina por dónde entra todo el tráfico durante la migración.

| Se relaciona con | Cómo |
|---|---|
| [[Facade]] | la fachada es su versión a escala de sistema |
| [[API Gateway]] | suele ser quien enruta, y puede quedarse al terminar |
| [[Adapter]] | traduce entre el modelo viejo y el nuevo |
| [[Arquitectura monolítica]] | el punto de partida |
| [[Arquitectura de microservicios]] | el destino más común, aunque no el único |

---

## Notas relacionadas

- [[Patrones arquitectónicos III]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué papel cumple la fachada y qué hace el primer día?
2. ¿Por qué mover el código sin mover los datos no separa nada?
3. ¿Qué significa expandir, migrar y contraer?
4. ¿Qué se paga por migrar de a poco?
