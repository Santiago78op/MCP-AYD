---
tema: Examen
fuente: "Final AyD2-2-26.pdf (08-Tareas/Parcial Final), 31/10/2026"
fecha: 2026-10-31
---

# Examen final: FerreExpress

| Criterio de la rúbrica | Puntos | Dónde está |
|---|---|---|
| 1. Arquitectura en componentes y conectores, estilos, pasos, drivers RF / calidad / restricción y diagrama de despliegue | 35 | Sección 1 (pasos en 1.1; caso de negocio en 1.2; drivers en 1.3 a 1.6; estilos en 1.7; componentes y conectores en 1.8; despliegue en 1.10) |
| 2. Dos estilos no utilizados: por qué no y qué problemas habrían causado | 20 | Sección 2 |
| 3. Fase 2: decisiones arquitectónicas con enfoque ágil y foco arquitectural | 25 | Sección 3 |
| 4. Puntos de unión entre arquitectura del software, arquitectura de la información y metodología | 20 | Sección 4 |

**Supuestos declarados.** (1) Las cifras que el enunciado no da (duración de los cortes de Wi-Fi, solicitudes por visita, capacidad por instancia, tiempos internos) son supuestos del arquitecto y se marcan como tales. (2) Los drivers de calidad se clasifican con la lista de **siete categorías** vista en clase (rendimiento, escalabilidad, disponibilidad, seguridad, mantenibilidad, usabilidad, fiabilidad). (3) Cada escenario lleva su prioridad como un par (importancia para el negocio, dificultad técnica) en A / M / B, en el formato de la tabla de escenarios del ejemplo READM visto en clase. (4) Las restricciones se ordenan con las **seis categorías** de clase y no se priorizan: todas son obligatorias. (5) Identificadores: `CU-nn` casos de uso, `EAC-nn` escenarios de atributo de calidad, `RE-nn` restricciones, `S1` a `S7` servicios, `D-nn` decisiones.

**Abreviaturas:** RF = requerimiento funcional · EAC = escenario de atributo de calidad · RE = restricción · p95 = el 95 % de las solicitudes · RPO = máximo de datos que se puede perder · RTO = tiempo máximo para restaurar el servicio · CDN = red de distribución de contenido (copias del catálogo cerca del usuario) · PWA = aplicación web instalable que funciona sin conexión · IdP = proveedor de identidad · SFTP = transferencia segura de archivos · PCI DSS = norma de seguridad de la industria de tarjetas de pago.

# 1. Arquitectura del sistema

## 1.1 Los pasos para proponer la arquitectura

El método sigue el de clase: el diseño arquitectónico es *«una transformación de los drivers hacia las distintas estructuras»*, con el caso de negocio como paso 0 y la identificación de drivers como etapa 1.

| Paso | Qué se hace | Resultado en este caso |
|---|---|---|
| 0. Caso de negocio | Frontera, diagrama de contexto, CDU de alto nivel (core) y primera descomposición | 1.2 |
| 1. Drivers RF | Un CDU expandido por cada proceso de negocio | 1.3: CU-01 a CU-12 |
| 2. Drivers de calidad | Escenarios de seis partes, con número | 1.4: EAC-01 a EAC-09 |
| 3. Drivers de restricción | Barrido de las seis categorías | 1.5: RE-01 a RE-13 |
| 4. Priorización | Elegir los drivers que deciden la arquitectura | 1.6 |
| 5. Estilos y patrones | Una decisión por driver crítico | 1.7 |
| 6. Componentes y conectores | Asignar responsabilidades y conectarlas | 1.8 |
| 7. Verificación | Recorrer los escenarios críticos sobre el diseño y comprobar que todo el enunciado quedó cubierto | 1.9 |
| 8. Despliegue | Asignar los componentes a nodos y comprobar las cuentas | 1.10 |

## 1.2 Caso de negocio (paso 0)

**Frontera.** El negocio que se modela es **la venta omnicanal y el inventario multisucursal de FerreExpress**: vender en línea y en mostrador, abastecer las sucursales y promocionar y supervisar las ventas. La contabilidad y la operación interna de la bodega quedan **fuera**; el ERP legado es externo.

**Actores y trabajadores.** Como en el ejemplo del hospital visto en clase, **las áreas son actores y las personas son trabajadores**. Actores del negocio: Cliente, Sucursal, Bodega central, Gerencia regional, Pasarela de pagos y Proveedor de SMS / email. Trabajadores (no se dibujan como actores): vendedor de mostrador, gerente de sucursal, bodeguero y administrador.

**Cambio de lente.** En el plano del **sistema** (1.3 en adelante), el vendedor, el gerente y el administrador **sí** son actores, porque usan el software. El mismo vendedor es trabajador frente al negocio y actor frente al sistema.

### 1.2.1 Diagrama de contexto

Un solo óvalo, el producto; las entidades alrededor, y cada flecha es un flujo con nombre.

![Figura 1. Diagrama de contexto del Sistema FerreExpress](../0-caso-negocio/contexto-ferreexpress.png)

### 1.2.2 CDU de alto nivel (core)

![Figura 2. CDU de alto nivel (core), plano del negocio](../0-caso-negocio/cdu-core-ferreexpress.png)

### 1.2.3 Primera descomposición

| Proceso de negocio | Actores | Lo resuelve en el sistema |
|---|---|---|
| CUN-01 Vender y reservar en mostrador | Cliente | S2 Inventario y Reservas, S1 Catálogo |
| CUN-02 Vender en línea con retiro en tienda o envío a domicilio | Cliente, Pasarela de pagos, Proveedor de SMS / email | S3 Pedidos y Pagos, S1, S4 Notificaciones |
| CUN-03 Promocionar y supervisar el desempeño de las sucursales | Gerencia regional, Proveedor de SMS / email | S5 Reglas y Configuración, S6 Reportes y Auditoría |
| CUN-04 Abastecer y controlar el inventario de cada sucursal | Bodega central, Sucursal | S7 Integración ERP, S2 |

Son cuatro procesos (entre 3 y 5, como pide el molde de clase) con **el mismo juego de actores** del core.

![Figura 3. Primera descomposición, plano del negocio](../0-caso-negocio/cdu-descomposicion-ferreexpress.png)

## 1.3 Drivers de requerimientos funcionales

Un CDU expandido por cada proceso de negocio, en el plano del sistema (sin estereotipos de negocio).

| ID | Caso de uso | Actor | Proceso | Origen en el enunciado | Servicio |
|---|---|---|---|---|---|
| CU-01 | Explorar el catálogo y el stock por sucursal | Cliente, Vendedor | CUN-01, CUN-02 | viñeta 1 | S1 Catálogo |
| CU-02 | Comprar en línea con retiro en tienda | Cliente, Pasarela de pagos | CUN-02 | viñeta 2 | S3 Pedidos y Pagos |
| CU-03 | Pedir envío a domicilio, `«extend»` de CU-02 `[dirección en zona metropolitana]` | Cliente (por CU-02) | CUN-02 | viñeta 2 | S3 |
| CU-04 | Cotizar y reservar en mostrador | Vendedor | CUN-01 | viñeta 3 | S2 Inventario y Reservas |
| CU-05 | Preparar y entregar el pedido | Vendedor | CUN-02 | viñeta 4, necesidad 5 | S3 |
| CU-06 | Avisar pedido listo, retrasos y promociones | Proveedor de SMS / email (el cliente lo recibe) | CUN-02, CUN-03 | viñeta 4 | S4 Notificaciones |
| CU-07 | Supervisar ventas y stock bajo por sucursal y consolidado | Gerente | CUN-03 | viñeta 5, necesidad 3 | S6 Reportes y Auditoría |
| CU-08 | Ajustar promociones, umbrales de stock bajo y horarios | Gerente, Administrador | CUN-03 | necesidad 4 | S5 Reglas y Configuración |
| CU-09 | Cargar el inventario de la bodega central | ERP legado (lote nocturno) | CUN-04 | integraciones | S7 Integración ERP |
| CU-10 | Reservar stock de forma atómica, `«include»` de CU-02 y CU-04 (reutilización) | (caso de apoyo) | CUN-01, CUN-02 | necesidad 2 | S2 |
| CU-11 | Autenticarse con su rol, `«include»` de CU-02, CU-04, CU-05, CU-07, CU-08 y CU-12 | (caso de apoyo) | todos | seguridad | Identidad + API Gateway |
| CU-12 | Registrar recepción y ajustes de stock en sucursal | Vendedor | CUN-04 | necesidades 3 y 5 | S2 |

CU-01 queda fuera de CU-11 a propósito: el catálogo es público (necesidad 1).

![Figura 4. CDU expandido de CUN-01 Vender y reservar en mostrador](../1-drivers-rf/cdu-expandido-fe-01-mostrador.png)

![Figura 5. CDU expandido de CUN-02 Vender en línea](../1-drivers-rf/cdu-expandido-fe-02-en-linea.png)

![Figura 6. CDU expandido de CUN-03 Promocionar y supervisar](../1-drivers-rf/cdu-expandido-fe-03-promocion.png)

![Figura 7. CDU expandido de CUN-04 Abastecer y controlar el inventario](../1-drivers-rf/cdu-expandido-fe-04-inventario.png)

## 1.4 Drivers de atributos de calidad

| ID | Categoría | Escenario (fuente · estímulo · artefacto · entorno · respuesta · **medida**) | Prioridad |
|---|---|---|---|
| EAC-01 | Rendimiento | Un cliente · busca un producto y su stock por sucursal · S1 Catálogo · pico de 3x en diciembre · responde desde la CDN y la caché de lectura · **< 800 ms p95** | (A, M) |
| EAC-02 | Disponibilidad | La pasarela de pagos o S3 deja de responder · un cliente intenta comprar · plataforma completa · operación normal · el Circuit Breaker se abre y el API Gateway pasa la compra a «solo consulta», el catálogo sigue · **cambio a solo consulta en ≤ 30 s; catálogo disponible el 100 % del tiempo de la falla; 99,5 % mensual (≤ 3 h 39 min de caída al mes)** | (A, A) |
| EAC-03 | Fiabilidad (consistencia) | Un cliente en línea y un vendedor · confirman la última unidad del mismo producto al mismo tiempo · S2 Inventario y Reservas · campaña · una sola reserva atómica gana y la otra recibe «sin stock» con alternativas de otra sucursal; el cambio se publica como evento · **0 unidades vendidas dos veces; stock reflejado en el catálogo en ≤ 2 min (meta 30 s)** | (A, A) |
| EAC-04 | Fiabilidad (tolerancia a fallos) | La red Wi-Fi de la tienda · se cae hasta 5 min (supuesto) mientras el vendedor cotiza · App de mostrador · sucursal en horario de atención · sigue cotizando con datos locales y encola las reservas como **provisionales**; al volver la red, sincroniza · **0 cotizaciones perdidas; sincronización en ≤ 30 s tras reconectar; 0 entregas con reserva provisional sin confirmar** | (A, M) |
| EAC-05 | Escalabilidad | Una campaña de marketing · triplica el tráfico en 10 min · clúster de contenedores · operación normal · autoescala horizontal por servicio · **capacidad x3 en ≤ 5 min, errores < 1 %, p95 del catálogo < 800 ms; vuelve a la base en ≤ 30 min al bajar el tráfico** | (A, M) |
| EAC-06 | Mantenibilidad (modificabilidad) | El gerente · cambia el umbral de stock bajo y crea una promoción de temporada · S5 Reglas y Configuración · operación normal · valida la regla y publica `ReglaCambiada` · **vigente en ≤ 5 min con 0 recompilaciones y 0 redespliegues** | (M, B) |
| EAC-07 | Seguridad (auditoría y menor privilegio) | Un vendedor · intenta cambiar un precio · API Gateway y S6 · operación normal · el rol vendedor no tiene ese permiso: se rechaza y se registra; todo cambio autorizado de precio, stock o estado se escribe en la bitácora · **100 % de los cambios con quién, cuándo y qué, registrados en ≤ 5 s, en bitácora de solo agregar** | (A, M) |
| EAC-08 | Seguridad (cumplimiento) | Un cliente · paga con tarjeta · S3 Pedidos y Pagos · operación normal · el cobro se hace en la pasarela certificada y la plataforma guarda solo un token · **0 datos de tarjeta en bases o registros; 100 % del tráfico cifrado (TLS 1.2 o superior)** | (A, B) |
| EAC-09 | Disponibilidad (recuperación) | Falla la zona A con la base primaria · desastre · base relacional · operación normal · conmutación automática a la réplica de la zona B; si se pierde la región, restauración desde el respaldo continuo copiado a otra región; logs y métricas centralizados alertan · **RPO ≤ 15 min (el respaldo continuo da ≤ 5 min), RTO ≤ 1 h (conmutación de zona ≤ 5 min), alerta en ≤ 1 min** | (A, A) |

## 1.5 Drivers de restricción

| Categoría | ID | Restricción |
|---|---|---|
| Tecnológicas | RE-01 | Cloud gestionado antes que infraestructura propia |
| | RE-02 | Las tablets de tienda trabajan sobre Wi-Fi inestable |
| Regulatorias / legales | RE-03 | No almacenar datos de tarjeta; usar pasarela certificada (PCI DSS) |
| | RE-04 | Datos de clientes con requisitos de protección |
| De negocio / presupuesto | RE-05 | Lanzamiento en 6 meses |
| | RE-06 | Presupuesto limitado |
| | RE-07 | Envío a domicilio solo en la zona metropolitana |
| Organizacionales | RE-08 | Equipo de 4 desarrolladores y 1 arquitecto |
| | RE-09 | Cada sucursal es una unidad de negocio con inventario y horarios propios; el gerente regional ve consolidado |
| Ambientales / físicas | RE-10 | 12 sucursales y una bodega central; vendedores con tablets en tienda |
| De integración | RE-11 | Pasarela de pagos externa |
| | RE-12 | Proveedor de SMS / email externo |
| | RE-13 | ERP legado de la bodega central: lote nocturno, sin API moderna |

## 1.6 Priorización: los drivers que deciden la arquitectura

Las restricciones no entran en la priorización (todas son obligatorias). De los escenarios de calidad, se toman los cinco con mayor importancia que, además, **cambian la estructura** si se los ignora:

| # | Driver | Por qué decide la arquitectura |
|---|---|---|
| 1 | EAC-03 Consistencia de stock | Obliga a un único dueño del stock con reserva atómica y a eventos para el catálogo |
| 2 | EAC-02 Disponibilidad diferenciada | Obliga a separar la lectura del catálogo de la compra, para que una falle sin la otra |
| 3 | EAC-09 Recuperación (RPO / RTO) | Obliga a réplica entre zonas y respaldo continuo |
| 4 | EAC-04 Mostrador sin conexión | Obliga a un cliente con base local y cola de sincronización |
| 5 | EAC-01 y EAC-05 Rendimiento con picos | Obligan a caché, CDN y autoescalado por servicio |

Con **RE-08** (4 desarrolladores) y **RE-06** (presupuesto) como límite de todo lo anterior: la solución tiene que ser **pocas piezas y gestionadas**.

## 1.7 Estilos: una combinación, cada uno con su driver

**Estilo principal: arquitectura orientada a servicios (SOA), un servicio por grupo de casos de uso.** Se sigue la escalera vista en clase: se definen los procesos, *se desarrollan como servicios*, cada servicio *evoluciona independientemente*, y la solución queda *distribuida en varios niveles*. Son **siete** servicios de grano grueso y no decenas: lo que puede mantener un equipo de cuatro (RE-08).

| Decisión | Estilo o patrón | Driver | Qué resuelve |
|---|---|---|---|
| D-01 | **SOA**, siete servicios | EAC-02, EAC-05, RE-08 | Una falla queda aislada en su servicio; cada uno escala por separado |
| D-02 | **Capas** dentro de cada servicio (API, negocio, datos) | EAC-06, RE-08 | Una sola plantilla de servicio para todo el equipo; cambios localizados |
| D-03 | **Eventos**: bus publicador / suscriptor | EAC-03, EAC-07, CU-06 | El catálogo se entera del stock en ≤ 2 min; auditoría y avisos se suscriben sin acoplar a nadie |
| D-04 | **Cliente-servidor** con cliente sin conexión primero | EAC-04, RE-02 | La tablet trabaja sin red y sincroniza al volver |
| D-05 | **Tuberías y filtros** para el lote del ERP | RE-13, CU-09 | Extraer, validar, transformar y cargar el archivo nocturno, cada filtro por separado |
| D-06 | Patrón **API Gateway** | EAC-07, EAC-02 | Un solo punto de entrada que aplica roles y el modo «solo consulta» |
| D-07 | Patrón **Circuit Breaker** | EAC-02 | Deja de llamar a la pasarela caída y devuelve la degradación en vez de colgar |
| D-08 | Táctica de **caché de lectura** (proyección del stock) y CDN | EAC-01, EAC-05 | El catálogo no consulta la base transaccional en cada visita |
| D-09 | **Reglas como datos** en un servicio de configuración | EAC-06 | Promociones, umbrales y horarios cambian sin recompilar ni redesplegar |

API Gateway y Circuit Breaker son patrones arquitectónicos de la lista vista en clase. **Combinación final:** SOA por fuera, capas por dentro, eventos entre servicios, cliente-servidor sin conexión primero en el mostrador y tuberías y filtros en la integración. Es la misma combinación del ejemplo READM (capas, SOA y eventos), más los dos estilos que piden la tablet y el ERP.

## 1.8 Estructura de componentes y conectores

![Figura 8. Componentes y conectores de la plataforma FerreExpress](../1-arquitectura/componentes-ferreexpress.png)

| Componente | Responsabilidad | Casos de uso | Drivers |
|---|---|---|---|
| Tienda en línea | Web y app del cliente | CU-01, CU-02, CU-03, CU-06 | EAC-01 |
| App de mostrador | Aplicación web instalable con base local y cola de sincronización | CU-01, CU-04, CU-05, CU-12 | EAC-04 |
| Panel gerencial | Indicadores y alertas | CU-07, CU-08 | RE-09 |
| API Gateway | Enrutamiento, roles, límite de tráfico, modo «solo consulta» | CU-11 | EAC-02, EAC-07 |
| Servicio de Identidad | Autenticación y roles cliente / vendedor / gerente / admin (gestionado) | CU-11 | EAC-07 |
| S1 Catálogo | Lectura 24/7; proyección del stock por sucursal en caché | CU-01 | EAC-01, EAC-02 |
| S2 Inventario y Reservas | Dueño único del stock por sucursal; reserva atómica | CU-04, CU-10, CU-12 | EAC-03 |
| S3 Pedidos y Pagos | Compra con retiro o envío, estados del pedido; Circuit Breaker hacia la pasarela | CU-02, CU-03, CU-05 | EAC-02, EAC-08 |
| S4 Notificaciones | SMS y email | CU-06 | RE-12 |
| S5 Reglas y Configuración | Promociones, umbrales, horarios por sucursal | CU-08 | EAC-06 |
| S6 Reportes y Auditoría | Panel consolidado, alertas de stock bajo, bitácora de solo agregar | CU-07 | EAC-07, RE-09 |
| S7 Integración ERP | Tuberías y filtros: extraer, validar, transformar, cargar | CU-09 | RE-13 |
| Bus de eventos | Publicador / suscriptor gestionado | todos | EAC-03 |
| Observabilidad | Logs centralizados y métricas | transversal | EAC-09 |

**Los conectores son de tres tipos:**

| Tipo de conector | Dónde | Por qué ese tipo |
|---|---|---|
| Llamada síncrona (HTTPS / REST) por interfaz | clientes → API Gateway → servicios; S3 → S2 (`IReservas`); S3 → pasarela | La reserva y el pago necesitan la respuesta antes de seguir |
| Evento asíncrono (publicador / suscriptor) | entre servicios, por el bus | Nadie espera a nadie: catálogo, avisos y auditoría reaccionan solos |
| Lote por archivo (SFTP) | ERP → S7 | Es lo único que el ERP sabe hacer (RE-13) |

| Evento | Publica | Consumen |
|---|---|---|
| `StockCambiado` | S2 | S1 (proyección en ≤ 2 min), S6 |
| `StockBajo` | S2 | S4, S6 |
| `PedidoConfirmado` / `PedidoListo` / `PedidoRetrasado` | S3 | S4, S6 |
| `PrecioCambiado` / `ReglaCambiada` | S5 | S1, S2, S6 |
| `InventarioERPCargado` | S7 | S2, S6 |

**Cómo se cumple la reserva atómica (EAC-03).** El stock de cada producto en cada sucursal es **una fila** de la base de S2, y solo S2 la escribe. La reserva es una sola sentencia condicional dentro de una transacción: *descontar la cantidad solo si el disponible alcanza*. Si dos canales llegan a la vez, la base los ordena, el primero descuenta y el segundo no afecta ninguna fila y recibe «sin stock». No hace falta transacción distribuida, porque la decisión vive en un solo servicio y en una sola fila. El catálogo, en cambio, es **eventualmente consistente**: se entera por `StockCambiado` en segundos, dentro de la ventana de 2 minutos que acepta el negocio.

## 1.9 Verificación: los escenarios críticos recorridos sobre el diseño

| Escenario | Recorrido por los componentes |
|---|---|
| EAC-02, se cae la pasarela | S3 abre su Circuit Breaker → el API Gateway marca la compra como no disponible → Tienda en línea muestra «solo consulta» → S1 sigue sirviendo desde caché y CDN, porque no depende de S3 |
| EAC-03, última unidad en dos canales | Tienda → Gateway → S3 → `IReservas` de S2; App de mostrador → Gateway → `IReservas` de S2 → una sola fila, uno gana → `StockCambiado` → S1 actualiza la proyección |
| EAC-04, se cae el Wi-Fi | App de mostrador cotiza con su base local → encola la reserva provisional → al volver, la cola llama a `IReservas`; si ya no hay stock, el vendedor lo ve antes de entregar |
| EAC-06, nueva promoción | Panel → Gateway → S5 guarda la regla → `ReglaCambiada` → S1 y S2 la aplican sin redesplegar |

**Cobertura del enunciado (nada queda sin lugar):**

| Del enunciado | Dónde se resuelve |
|---|---|
| Necesidad 1, disponibilidad diferenciada | S1 separado de S3, Circuit Breaker, CDN (EAC-02) |
| Necesidad 2, consistencia de stock | S2 dueño único, reserva atómica, eventos (EAC-03) |
| Necesidad 3, multi-sucursal | Inventario por sucursal en S2, horarios en S5, consolidado en S6 (RE-09) |
| Necesidad 4, reglas variables | S5, reglas como datos (EAC-06) |
| Necesidad 5, trazabilidad y auditoría | S6 suscrito a todos los eventos, bitácora de solo agregar (EAC-07) |
| Necesidad 6, cumplimiento | Pasarela certificada, solo token (EAC-08) |
| Pico de 3x, latencia y disponibilidad | Autoescalado, caché, CDN (EAC-01, EAC-05) |
| Integraciones | Pasarela en S3, SMS / email en S4, ERP en S7 |
| Tablets con Wi-Fi inestable | App de mostrador sin conexión primero (EAC-04) |
| RPO, RTO, logs y métricas | Réplica entre zonas, respaldo continuo, observabilidad (EAC-09) |
| Roles y menor privilegio | Identidad y API Gateway (EAC-07) |
| 4 desarrolladores, presupuesto, cloud gestionado | Siete servicios, todo gestionado (RE-01, RE-06, RE-08) |

## 1.10 Diagrama de despliegue

![Figura 9. Diagrama de despliegue, Fase 1](../1-arquitectura/despliegue-ferreexpress.png)

**Las cuentas (supuestos de tamaño, contenedores de 0,5 vCPU y 1 GB):**

| Nodo | Tamaño en Fase 1 | Driver |
|---|---|---|
| Clúster de contenedores | S1: 2 a 6 instancias · S2, S3: 2 a 4 · S4, S5, S6: 1 a 2 · S7: tarea programada que corre de noche y se apaga | EAC-05, RE-06: mínimo 2 en lo crítico (una por zona), el resto crece solo con el pico |
| Base relacional gestionada | Primaria en zona A, réplica en espera en zona B, réplica de lectura para S6, respaldo continuo copiado a otra región | EAC-09: RPO ≤ 5 min y conmutación ≤ 5 min, dentro de 15 min y 1 h |
| Caché gestionada | 2 nodos (zona A y B) | EAC-01 |
| CDN | Pago por uso | EAC-01, RE-06 |

99,5 % mensual permite **3 h 39 min** de caída al mes: con dos zonas y conmutación automática, una falla de zona cuesta minutos, no horas.

# 2. Dos estilos que no se usaron

Se eligen dos de la lista de estilos vista en clase: **monolítico** y **microservicios**. Son los dos extremos de la decisión que se tomó (SOA de grano grueso), así que explicar por qué no van justifica, a la vez, por qué la solución quedó en el medio.

| | Monolítico | Microservicios |
|---|---|---|
| Qué es | Toda la aplicación en una sola unidad que se construye, despliega y escala junta | Muchos servicios muy pequeños, uno por capacidad o entidad, cada uno con su base y su despliegue |
| Por qué no se usó | Viola la **disponibilidad diferenciada** (necesidad 1, EAC-02) y obliga a **escalar todo por el catálogo** (EAC-05, RE-06) | Excede lo que mantienen **4 desarrolladores** (RE-08) y complica la **reserva atómica** (EAC-03) |

**Problemas si se hubiese usado el monolítico:**

1. **Una falla tumba todo.** Un error de memoria en el módulo de pagos, o un pico de compras, detiene también el catálogo, porque corren en el mismo proceso. La necesidad 1 exige justo lo contrario: catálogo 24/7 aunque falle la compra.
2. **Escalar cuesta de más.** En diciembre el que crece es el catálogo (lecturas), pero hay que replicar la aplicación entera, con pedidos, reportes e integración incluidos: se paga capacidad que no se usa (RE-06).
3. **Todo cambio es un despliegue completo.** Corregir un reporte obliga a redesplegar también la compra, en plena temporada, con el riesgo de romper lo que funcionaba.
4. **Lo que sí habría tenido a favor**, y se reconoce: es más rápido de construir en 6 meses. Por eso la solución usa solo **siete** servicios con **la misma plantilla de capas**: se toma lo simple del monolito sin su punto único de falla.

**Problemas si se hubiese usado microservicios:**

1. **No alcanza el equipo.** Partir por entidad (producto, precio, sucursal, carrito, pedido, pago, envío, cliente, promoción, notificación, reporte…) da 20 a 30 servicios: más de 5 por desarrollador, cada uno con su repositorio, su despliegue, su monitoreo y su versión de contrato (RE-08).
2. **La reserva atómica se vuelve distribuida.** Si stock, carrito y pedido son servicios con bases separadas, confirmar un pedido necesita una **saga** (una secuencia de pasos con compensaciones en vez de una sola transacción). Mientras la saga no termina, la misma unidad puede quedar tomada por dos canales: es exactamente lo que prohíbe la necesidad 2.
3. **La latencia se encadena.** Una página de catálogo que consulta producto, precio, promoción y stock en cuatro servicios suma cuatro saltos de red, y pone en riesgo los 800 ms p95 (EAC-01).
4. **El costo base sube.** Cada servicio necesita al menos dos instancias para estar disponible: con 25 servicios son 50 instancias encendidas aunque no haya tráfico (RE-06).

# 3. Fase 2: crecer sin reescribir

## 3.1 El enfoque: ágil con foco arquitectural

Se sigue el **proceso Scrum en la arquitectura** visto en clase, donde la arquitectura no desaparece sino que tiene sus pasos dentro del ciclo: **especificar** los casos de uso (paso 1), **priorizarlos** (paso 2), construir la **arquitectura base** en el primer sprint (paso 4) y **refinarla** del sprint 1 al n (paso 9). La Fase 2 es **refinamiento**: la arquitectura de la sección 1 es la base y no se reemplaza.

El puente entre la arquitectura y lo ágil son los **requisitos significativos para la arquitectura**: los que, si faltaran, harían que la arquitectura fuera otra. En la Fase 2 son estos:

| ID | Requisito significativo | Medida |
|---|---|---|
| EAC-10 | Escalabilidad del catálogo | De ~50 000 a ~500 000 visitas por día (10x) con **< 800 ms p95** |
| EAC-11 | Escalabilidad de compra | De ~500 a ~2 500 pedidos por día (5x) con **0 sobreventas** |
| EAC-12 | Multi-región | 20 sucursales en otra región cloud y con otros horarios; **mismo RPO ≤ 15 min y RTO ≤ 1 h** en las dos regiones |
| RE-14 | Sin reescribir | **0 servicios reescritos**; solo configuración, infraestructura y cambios dentro de un servicio |
| RE-15 | Costo proporcional | El costo crece con el uso; **nada de capacidad comprada por adelantado** |
| RE-08 | El equipo no crece | Todo lo nuevo debe ser automático o gestionado |

## 3.2 Las decisiones arquitectónicas

| ID | Decisión | Requisito | Qué cambia | Qué no cambia |
|---|---|---|---|---|
| D-10 | **CDN y caché más agresivas**: el catálogo se sirve desde el borde con vigencia de 60 s, menor que la ventana de 2 min | EAC-10, RE-15 | Configuración de la CDN y del caché de S1 | El código de S1 |
| D-11 | **Autoescalado por métrica con mínimos bajos** y techo por presupuesto | EAC-10, EAC-11, RE-15 | Parámetros del clúster | Los servicios |
| D-12 | **Inventario particionado por sucursal**: cada sucursal tiene una **región hogar** donde vive su stock | EAC-11, EAC-12 | El esquema de S2 agrega la clave de sucursal como clave de partición | La reserva atómica sigue siendo una fila en una base |
| D-13 | **Segunda región con la misma plantilla de infraestructura como código** | EAC-12, RE-08 | Se despliega la plantilla en la región B | Los siete servicios, idénticos |
| D-14 | **Replicación de eventos entre regiones** | EAC-12 | El bus de la región B reenvía sus eventos a la región A | Los publicadores y suscriptores |
| D-15 | **Horarios y zona horaria como datos** en S5 | EAC-12 | Registros nuevos en S5 | El código: es la misma decisión D-09 |
| D-16 | **Pruebas de carga automáticas en el pipeline** como criterio de aceptación: si el p95 a 10x pasa de 800 ms, no se libera | EAC-10, RE-08 | El pipeline de integración | Nada del producto |
| D-17 | **Lo que se decide NO hacer**: no partir en microservicios ni reescribir | RE-14, RE-08 | Nada | Todo: es la decisión que protege al equipo |

![Figura 10. Despliegue de la Fase 2: dos regiones con la misma plantilla](../3-fase2/despliegue-fase2-ferreexpress.png)

## 3.3 La demostración: las cuentas

**Supuestos:** 8 solicitudes de catálogo por visita, 15 % del tráfico del día en la hora pico, la campaña triplica el pico, la CDN atiende el 80 % en Fase 1 y el 90 % con D-10, y cada instancia de S1 atiende 25 solicitudes por segundo con p95 < 800 ms (se confirma con la prueba de carga de D-16).

| Cálculo | Día 1 | Fase 2 |
|---|---|---|
| Solicitudes de catálogo por día | 50 000 × 8 = 400 000 | 500 000 × 8 = 4 000 000 |
| Hora pico (15 %) | 60 000 / h ≈ 17 por segundo | 600 000 / h ≈ 167 por segundo |
| Pico de campaña (x3) | ≈ 50 por segundo | ≈ 500 por segundo |
| Lo que llega a S1 tras la CDN | 20 % → ≈ 10 por segundo | 10 % → ≈ 50 por segundo |
| Instancias de S1 en el pico | 2 (mínimo por disponibilidad) | 2 por región, hasta 3 en campaña |

**Conclusión:** el tráfico se multiplica por 10, pero lo que llega a los servidores apenas sube (de ~10 a ~50 solicitudes por segundo), porque lo absorbe la CDN, que **se paga por uso**. El costo sigue al tráfico, que es lo que pide RE-15.

| Compra | Día 1 | Fase 2 |
|---|---|---|
| Pedidos por día | 500 | 2 500 |
| En la hora pico con campaña (15 % × 3) | ≈ 225 / h ≈ 0,06 por segundo | ≈ 1 125 / h ≈ 0,3 por segundo |
| Reservas por segundo que admite una fila (≈ 10 ms por reserva, supuesto) | ≈ 100 | ≈ 100, y con D-12 cada región reserva solo sus sucursales |

**Conclusión:** el volumen de compra no es el cuello de botella; el riesgo real es que muchos compren **el mismo producto en la misma sucursal** durante una campaña, y eso lo resuelve la reserva sobre una sola fila, que no cambia con la Fase 2.

| Costo | Cómo crece |
|---|---|
| CDN | Proporcional a las visitas (pago por uso) |
| Contenedores | Proporcional a la carga real, con mínimos de 2 por servicio crítico |
| Región B | Se crea cuando abre la primera sucursal nueva, no antes |
| Base de la región B | Del tamaño de las 20 sucursales, no de las 32 |

## 3.4 El plan en sprints (2 semanas, con criterio arquitectónico de terminado)

| Sprint | Contenido | Terminado cuando |
|---|---|---|
| 0, investigación | Prueba de carga a 10x sobre una copia del sistema; medir dónde se rompe | Hay números por servicio |
| 1 | D-10, D-11, D-16 | Catálogo a 10x con p95 < 800 ms en el pipeline |
| 2 | D-12, migración del stock a la clave de sucursal | 0 sobreventas en la prueba de concurrencia |
| 3 | D-13, D-14, D-15, piloto con 3 sucursales nuevas | RPO y RTO medidos en la región B |
| 4 | Las 17 sucursales restantes; panel nacional consolidado | El gerente ve las 32 sucursales en un solo panel |
| 5 | Ensayo de la campaña nacional con observabilidad | El autoescalado sube y baja dentro de lo medido en EAC-05 |

# 4. Puntos de unión entre arquitectura del software, arquitectura de la información y metodología

**Qué es cada una, según el material de clase:**

| | Definición |
|---|---|
| Arquitectura del software | La estructura del sistema: sus componentes, sus relaciones y las propiedades visibles de cada uno (sección 1) |
| Arquitectura de la información | Según la NT2 de la unidad 3, la organización de los **contenidos** para el usuario: categorías, etiquetas, navegación y búsqueda. En la lámina de arquitectura empresarial, el dominio de la información es el **modelo de datos**. Se usan las dos lecturas y se dice cuál en cada punto |
| Metodología | Scrum con los pasos de arquitectura vistos en clase: especificación y priorización de casos de uso, arquitectura base y refinamiento |

**Los puntos de unión en FerreExpress:**

| # | Punto de unión | Arquitectura del software | Arquitectura de la información | Metodología |
|---|---|---|---|---|
| 1 | **El catálogo** | S1 con caché, CDN e índice de búsqueda | Taxonomía de productos (categoría, subcategoría, producto), etiquetas y filtro por sucursal (contenidos) | CU-01 es el primer elemento del backlog: sin catálogo no hay compra ni mostrador |
| 2 | **Los roles** | Tres clientes y un API Gateway que aplica cliente / vendedor / gerente / admin | Una navegación distinta por perfil: qué ve y en qué orden cada uno (contenidos) | Los casos de uso se especifican y priorizan por actor (pasos 1 y 2 de Scrum) |
| 3 | **Los estados del pedido** | Los nombres de los eventos del bus (`PedidoListo`, `PedidoRetrasado`) son el contrato entre servicios | Un vocabulario controlado: las mismas palabras en la pantalla, en el SMS y en el panel (contenidos) | Criterios de aceptación escritos con ese vocabulario |
| 4 | **La sucursal como unidad** | Inventario por sucursal en S2, partición por sucursal en la Fase 2, consolidado en S6 | El modelo de datos: sucursal, producto, stock y pedido, y la jerarquía sucursal → región (datos) | Se refina sprint a sprint (paso 9): la partición de D-12 llega en la Fase 2, sin rehacer |
| 5 | **Las reglas variables** | S5, reglas como datos | Promociones, umbrales y horarios tratados como contenido que el negocio administra | Cambian **fuera** del ciclo de sprints: el negocio los ajusta sin esperar un despliegue |
| 6 | **La auditoría** | S6 suscrito a todos los eventos, bitácora de solo agregar | Cada contenido sensible (precio, stock, estado) lleva sus metadatos de quién, cuándo y qué (datos) | Criterio de terminado transversal: ninguna historia que cambie esos datos se acepta sin su registro |

**La unión en el tiempo.** La NT2 relaciona las etapas de la arquitectura de la información con las fases de las metodologías: **investigación → organización → diseño** corresponden a **Inicio / Elaboración / Construcción** en RUP y a **Exploración / Planificación / Producción** en XP. En este caso:

| Etapa de la arquitectura de la información | Metodología (Scrum con foco arquitectural) | Arquitectura del software |
|---|---|---|
| Investigación: cómo buscan clientes y vendedores, qué palabras usan | Sprint 0: especificación de casos de uso y requisitos significativos | Drivers (1.3 a 1.6) |
| Organización: taxonomía, navegación por rol, vocabulario de estados | Priorización del backlog | Estilos y componentes (1.7, 1.8) |
| Diseño: pantallas, etiquetas y búsqueda | Arquitectura base y refinamiento en cada sprint | Despliegue y Fase 2 (1.10, sección 3) |

**La bisagra entre las tres son los requisitos significativos para la arquitectura** (NT3 de la unidad 3): la consistencia de stock (necesidad 2) es a la vez una regla del modelo de datos, la razón de que S2 sea dueño único y la historia de mayor prioridad del backlog. Cuando un requisito toca las tres, ahí está el punto de unión.

# Referencias

- Enunciado del examen final, *FerreExpress*. Análisis y Diseño de Sistemas II, USAC, segundo semestre de 2026.
- Material de clase: drivers arquitectónicos (RF, calidad y restricción), estilos y patrones arquitectónicos, diagramas de componentes y de distribución (despliegue), proceso Scrum en la arquitectura y arquitectura empresarial.
- Material de clase, *Calidad del Software Parte II*: ejemplo del Sistema de Transporte READM (escenarios EAC con prioridad; combinación de capas, SOA y eventos).
- Moyares, Y. y Bretones, M. *La Arquitectura de la Información en el ciclo de vida del software* (NT2, unidad 3). UCI, 2010.
- Navarro, M. y otros. *Arquitectura de Software y Metodologías Ágiles* (NT3, unidad 3). U.N.S.J.
- Bass, L., Clements, P. y Kazman, R. *Software Architecture in Practice*. Addison-Wesley, 3.ª ed., 2012.
