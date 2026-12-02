---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Access Token

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.


> Una cadena de caracteres sin aparente significado, pero que el servidor puede descifrar y con la que comprueba la autenticidad del usuario.

*Fuente de la definición: Blancarte. microservices.io: el gateway "autentica la petición y pasa un token de acceso que identifica de forma segura al solicitante".*

**El problema.** Mandar usuario y contraseña en cada petición multiplica los puntos donde pueden robarse: el dispositivo, la red, los registros del servidor. "Una vez que el password se envía al servidor no sabemos por cuántas personas o servicios pasará". Y guardar sesiones en la memoria del servidor impide repartir la carga.

**La solución.** Las credenciales se envían **una vez**. El servidor responde con un token firmado y con vencimiento; el cliente lo guarda y lo manda en cada petición. El servidor **verifica la firma**, sin consultar nada.

## Cómo funciona

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as Servidor de autenticación
    participant S as Servicio
    C->>A: usuario y contraseña
    A-->>C: token firmado, con vencimiento
    loop cada petición
        C->>S: petición + token
        S->>S: verificar firma y vencimiento
        S-->>C: respuesta
    end
    Note over C,A: al vencer, se vuelve a autenticar
```

| Participante | Rol |
|---|---|
| **Emisor** | valida credenciales y firma el token |
| **Cliente** | guarda el token y lo envía |
| **Servicio** | verifica firma y vencimiento |

## Implementación

```typescript
import { createHmac, timingSafeEqual } from 'node:crypto'
const b64 = (o: object) => Buffer.from(JSON.stringify(o)).toString('base64url')
const firma = (datos: string, clave: string) => createHmac('sha256', clave).update(datos).digest('base64url')

function emitir(claims: Record<string, unknown>, clave: string, segundos: number, ahora: number): string {
  const cabecera = b64({ alg: 'HS256', typ: 'JWT' })
  const carga = b64({ ...claims, iat: ahora, exp: ahora + segundos })
  return `${cabecera}.${carga}.${firma(`${cabecera}.${carga}`, clave)}`           // header.payload.signature
}
function verificar(token: string, clave: string, ahora: number): Record<string, unknown> {
  const [cabecera, carga, f] = token.split('.')
  const esperada = firma(`${cabecera}.${carga}`, clave)
  if (f.length !== esperada.length || !timingSafeEqual(Buffer.from(f), Buffer.from(esperada))) throw new Error('Firma inválida')
  const claims = JSON.parse(Buffer.from(carga, 'base64url').toString())
  if (ahora >= claims.exp) throw new Error('Token expirado')
  return claims
}
const CLAVE = 'clave-del-servidor', t = 1_000_000
const token = emitir({ sub: 'ana', rol: 'cliente' }, CLAVE, 900, t)                // login: se emite una vez
console.log('partes:', token.split('.').length, '| largo:', token.length)
console.log('válido  →', verificar(token, CLAVE, t + 60))
console.log('la carga se lee sin la clave:', Buffer.from(token.split('.')[1], 'base64url').toString())
const [c, , f] = token.split('.')
const adulterado = `${c}.${b64({ sub: 'ana', rol: 'admin', iat: t, exp: t + 900 })}.${f}`
for (const [nombre, tk, cuando] of [['adulterado', adulterado, t + 60], ['expirado', token, t + 901], ['otra clave', emitir({ sub: 'x' }, 'otra', 900, t), t]] as const) {
  try { verificar(tk, CLAVE, cuando) } catch (e) { console.log(`${nombre} → ${(e as Error).message}`) }
}
```

Salida:

```text
partes: 3 | largo: 157
válido  → { sub: 'ana', rol: 'cliente', iat: 1000000, exp: 1000900 }
la carga se lee sin la clave: {"sub":"ana","rol":"cliente","iat":1000000,"exp":1000900}
adulterado → Firma inválida
expirado → Token expirado
otra clave → Firma inválida
```

Un **JWT** (RFC 7519) es "un medio compacto y seguro para URL de representar *claims* entre dos partes": tres partes en base64url separadas por puntos, `cabecera.carga.firma`.

| Prueba | Resultado |
|---|---|
| token válido | devuelve los datos del usuario |
| **carga cambiada** a `rol: admin` conservando la firma | `Firma inválida` |
| pasado el `exp` | `Token expirado` |
| firmado con otra clave | `Firma inválida` |

> [!warning] Firmado no es cifrado
> La cuarta línea de la salida muestra la carga **leída sin la clave**. Cualquiera que tenga el token ve su contenido: en un JWT no van contraseñas ni datos sensibles. La firma impide **modificarlo**, no leerlo.

| *Claim* registrado | Significado |
|---|---|
| `iss` | quién emitió el token |
| `sub` | a quién identifica |
| `aud` | para quién es |
| `exp` | vencimiento: a partir de ese momento **no debe aceptarse** |
| `nbf` | no válido antes de |
| `iat` | cuándo se emitió |
| `jti` | identificador único del token |

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| API REST y aplicaciones distribuidas | el servidor no guarda sesión |
| Microservicios | la identidad viaja con la petición |
| Hay balanceo de carga | cualquier instancia puede verificar el token |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| la contraseña viaja una sola vez | un token robado sirve **hasta que vence**: no se puede revocar fácilmente |
| servidor sin estado: escala horizontalmente | hay que elegir bien dónde lo guarda el cliente |
| cualquier servicio verifica sin consultar | la carga es legible |
| lleva datos del usuario y sus permisos | vencimientos cortos obligan a renovar |

## Por qué es arquitectónico y con qué se implementa

Define cómo **se autentica cada interacción** entre cliente y servicios y entre los servicios mismos: todos tienen que entender el mismo token.

| Se implementa con | Dónde |
|---|---|
| **Memento** | el token es un estado que el cliente guarda y devuelve sin poder alterarlo |
| **Proxy de protección** | quien verifica el token antes de dejar pasar |
| **Chain of Responsibility** | el filtro de autenticación en la cadena de la petición |

Es lo que hace posible el **Load Balance** sin sesiones pegadas. En una aplicación web, la autorización se verifica **en el servidor, en cada acceso a datos**; el token no reemplaza esa comprobación (*33-nextjs-renderizado-datos-y-cache* (segundo cerebro)).

---

## Notas relacionadas

- [[Patrones arquitectónicos II]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Access Token y cómo funciona?
2. ¿Por qué Access Token es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Access Token y qué costo trae?
