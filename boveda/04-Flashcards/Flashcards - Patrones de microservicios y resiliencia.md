---
tema: Arquitectura de software
fuente: "COMPLEMENTO — no es material de clase. Salen de las fichas de Patrones arquitectónicos III y de Arquitectura de microservicios, con sus fuentes"
fecha: 2026-12-28
---

# Flashcards — Patrones de microservicios y resiliencia

Compatible con el plugin **Spaced Repetition** de Obsidian: cada tarjeta es una línea con la
pregunta, el separador de dos signos de dos puntos, y la respuesta.

Salen de [[Patrones arquitectónicos III]], sus ocho fichas y [[Arquitectura de microservicios]].
**Todo es complemento**: ninguna de estas tarjetas sale de una diapositiva.

#flashcards/patrones-microservicios

¿Qué problema resuelve Transactional Outbox?::La **doble escritura**: guardar en la base y publicar en el broker no comparten transacción. El evento se guarda en la misma transacción y un relevo lo publica después.

¿Qué garantía de entrega da el outbox?::**Al menos una vez**: el evento no se pierde, pero puede repetirse. El consumidor tiene que ser idempotente.

¿Qué es una saga?::Una secuencia de **transacciones locales** entre servicios; si un paso falla, los anteriores se deshacen con **compensaciones**.

¿Qué diferencia hay entre saga orquestada y coreografiada?::En la **orquestada** un coordinador conoce los pasos; en la **coreografiada** cada servicio reacciona al evento del anterior.

¿Por qué compensar no es lo mismo que un ROLLBACK?::La compensación es **otra operación, posterior y visible**; mientras tanto otros pudieron ver el dato intermedio.

¿Qué separa CQRS?::El **modelo** para cambiar la información del modelo para **leerla**.

¿CQRS obliga a usar dos bases o Event Sourcing?::**No.** Los dos modelos pueden compartir la base, y Event Sourcing es otro patrón.

¿Cuál es la fuente de verdad en Event Sourcing?::La **secuencia de eventos**. El estado actual se calcula volviéndolos a aplicar.

¿Para qué sirve un snapshot en Event Sourcing?::Para reconstruir el estado sin repetir **toda** la historia: se parte de la foto y se aplican solo los eventos posteriores.

¿Qué hace la fachada de Strangler Fig?::Recibe todo el tráfico y decide, función por función, si va al sistema **viejo** o al **nuevo**. Volver atrás es cambiar la ruta.

¿Qué significa expandir, migrar y contraer?::Crear lo nuevo **al lado**, copiar y cambiar, y borrar lo viejo **solo al final**.

¿Qué diferencia hay entre Bulkhead y Circuit Breaker?::**Bulkhead** limita **cuántos recursos** gasta un destino; **Circuit Breaker** decide **dejar de llamarlo** cuando falla.

¿Qué es la contrapresión?::Que el componente saturado **avise a quien le manda trabajo** para que baje el ritmo, en vez de acumular en una cola sin límite.

¿Por qué agrandar la cola no arregla una sobrecarga permanente?::La cola absorbe **picos**. Si siempre llega más de lo que se procesa, solo **retrasa** el problema y agrega espera.

¿Hacia dónde apuntan las dependencias en la arquitectura hexagonal?::**Hacia adentro**: la base de datos y la pantalla dependen de los puertos que define la aplicación.

¿Qué diferencia a un adaptador primario de uno secundario?::El **primario** inicia la conversación (API, prueba); el **secundario** lo usa la aplicación (base, broker).

¿Qué define a los microservicios como estilo?::Una **sola aplicación** hecha de servicios por **capacidad de negocio**, con datos propios y **desplegables por separado**.

¿Qué es un monolito distribuido?::Servicios que hay que desplegar **juntos** o que comparten tablas: el costo de la red **sin** la independencia.
