---
tema: Arquitectura de software
fuente: 'COMPLEMENTO — Fuente: Oscar Blancarte — *Introducción a la Arquitectura de Software* (Load Balancer · Service Registry · Service Discovery · API Gateway · Access Token · Single Sign On · Circuit Breaker · Log aggregation) Contraste: Chris Richardson — microservices.io (API Gateway · Service Registry · Client-side discovery · Access Token · Log aggregation) · Martin Fowler — Circuit Breaker · nginx — load balancing · RFC 7519 — JSON Web Token · OpenID Connect · apuntes de AYD2 (USAC) Migrada desde el segundo cerebro (arquitectura-software/patrones/18-patrones-arquitectonicos-ii.md) el 2026-12-02.'
fecha: 2026-10-01
---

# Single Sign On (SSO)

> [!note] Complemento — no es material de clase
> Ficha migrada del segundo cerebro el 2026-12-02; el texto se movió sin cambios. Fuentes externas en el frontmatter. Para el examen manda [[Patrones arquitectónicos]].

> El código se ejecutó con Node 26 y pasó la revisión estricta de TypeScript el 2026-10-01; las salidas son las reales. El token usa HMAC-SHA256 de verdad.


> Centraliza la autenticación de usuarios en un componente independiente, de modo que accedan a múltiples aplicaciones con una única credencial.

*Fuente de la definición: Blancarte.*

**El problema.** Con varias aplicaciones en una organización, los usuarios tienen que "recordar las credenciales para cada aplicación, lo que reduce la productividad"; los nombres de usuario no coinciden entre sistemas, y cada aplicación necesita su propia administración de cuentas.

**La solución.** Sacar la autenticación de cada aplicación a un **componente central** cuya única responsabilidad es autenticar. Las aplicaciones redirigen ahí; si el usuario ya tiene sesión en ese componente, vuelve con un token sin escribir nada.

## Cómo funciona

```mermaid
sequenceDiagram
    actor U as Usuario
    participant A as Aplicación
    participant I as Proveedor de identidad
    U->>A: entrar
    A-->>U: redirigir al proveedor
    U->>I: ¿hay sesión?
    alt sin sesión
        I-->>U: pedir usuario y contraseña
        U->>I: credenciales
    end
    I-->>U: redirigir con token
    U->>A: token
    A->>I: validar token
    A-->>U: acceso
```

| Participante | Rol |
|---|---|
| **Proveedor de identidad** | el único que ve contraseñas; mantiene la sesión central |
| **Aplicaciones** | confían en el proveedor y validan su token |
| **Usuario** | se autentica una vez |

## Implementación

```typescript
import { createHmac } from 'node:crypto'
const firmar = (s: string, k: string) => createHmac('sha256', k).update(s).digest('hex').slice(0, 16)
class ProveedorIdentidad {                             // el único que ve contraseñas
  private usuarios = new Map([['ana', 'secreta']]); private sesiones = new Set<string>(); private clave = 'clave-idp'
  logins = 0
  autenticar(navegador: Navegador, usuario?: string, password?: string): string | null {
    if (!navegador.cookieIdp) {                        // sin sesión en el IdP: pide credenciales
      if (!usuario || this.usuarios.get(usuario) !== password) return null
      this.logins++; navegador.cookieIdp = usuario; this.sesiones.add(usuario)
    }
    const u = navegador.cookieIdp
    return `${u}.${firmar(u, this.clave)}`             // token firmado para la aplicación
  }
  validar(token: string) { const [u, f] = token.split('.'); return f === firmar(u, this.clave) ? u : null }
}
interface Navegador { cookieIdp?: string }
class Aplicacion {
  nombre: string; private idp: ProveedorIdentidad
  constructor(nombre: string, idp: ProveedorIdentidad) { this.nombre = nombre; this.idp = idp }
  entrar(nav: Navegador, usuario?: string, password?: string): string {
    const token = this.idp.autenticar(nav, usuario, password)          // "redirección" al IdP
    if (!token) return `${this.nombre}: el IdP pide iniciar sesión`
    const quien = this.idp.validar(token)
    return quien ? `${this.nombre}: bienvenida, ${quien}` : `${this.nombre}: token inválido`
  }
}
const idp = new ProveedorIdentidad(); const nav: Navegador = {}
const correo = new Aplicacion('Correo', idp), nomina = new Aplicacion('Nómina', idp), wiki = new Aplicacion('Wiki', idp)
console.log(correo.entrar(nav))
console.log(correo.entrar(nav, 'ana', 'secreta'))
console.log(nomina.entrar(nav))                        // sin volver a escribir la contraseña
console.log(wiki.entrar(nav))
console.log('veces que se escribió la contraseña:', idp.logins, '| aplicaciones:', 3)
console.log(new Aplicacion('Falsa', idp).entrar({ cookieIdp: undefined }, 'ana', 'mala'))
```

Salida:

```text
Correo: el IdP pide iniciar sesión
Correo: bienvenida, ana
Nómina: bienvenida, ana
Wiki: bienvenida, ana
veces que se escribió la contraseña: 1 | aplicaciones: 3
Falsa: el IdP pide iniciar sesión
```

La contraseña se escribió **una vez** para tres aplicaciones: Nómina y Wiki entraron sin pedirla, porque el navegador ya tenía sesión con el proveedor.

En la práctica se hace con **OpenID Connect**, que agrega identidad sobre OAuth 2.0. Sus roles: el usuario final, la *relying party* ("una aplicación que delega su autenticación de usuarios en un proveedor") y el proveedor OpenID. El resultado es un **token de identidad** con, como mínimo, el identificador del usuario y cómo y cuándo se autenticó.

## Cuándo usarlo

| Situación | Por qué |
|---|---|
| Una organización con varias aplicaciones | una sola cuenta |
| "Iniciar sesión con…" un proveedor externo | se delega la identidad |
| Se quiere administrar usuarios y políticas en un solo lugar | altas, bajas, segundo factor |

## Ventajas y costos

| Ventajas | Costos |
|---|---|
| una credencial que recordar | **punto único de falla**: si cae el proveedor, no entra nadie a nada |
| las aplicaciones no manejan contraseñas | una cuenta comprometida abre **todas** las aplicaciones |
| políticas de seguridad centralizadas | la configuración es compleja por las redirecciones |
| experiencia fluida: el usuario casi no nota el salto | cerrar sesión en todas partes es difícil |

## Por qué es arquitectónico y con qué se implementa

Cambia cómo **todas** las aplicaciones autentican: ninguna guarda contraseñas y todas dependen del mismo componente. Quitarlo obliga a rehacer el inicio de sesión de cada una.

Es además un patrón de **usabilidad**: menos credenciales que recordar es la heurística 6 de *01-heuristicas-de-nielsen* (segundo cerebro) aplicada a la organización entera.

| Se implementa con | Dónde |
|---|---|
| **Access Token** | lo que el proveedor entrega a cada aplicación |
| **Facade** | el proveedor es la entrada única a la identidad |
| **Proxy de protección** | cada aplicación verifica antes de dejar pasar |

---

## Notas relacionadas

- [[Patrones arquitectónicos II]] — la familia y cómo distinguir sus patrones
- [[Patrones arquitectónicos]] — lo que dio la clase

## Preguntas de repaso

*Generadas por un agente a partir de esta nota; respondelas con lo que dice la nota.*

1. ¿Qué problema resuelve Single Sign On (SSO) y cómo funciona?
2. ¿Por qué Single Sign On (SSO) es un patrón arquitectónico y no de diseño?
3. ¿Cuándo conviene usar Single Sign On (SSO) y qué costo trae?
