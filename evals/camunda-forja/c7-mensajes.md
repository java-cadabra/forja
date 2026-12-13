---
type: Caso
title: "C7 · Mensajes: a qué reserva llega y qué pasa si nadie lo espera"
description: "Los mensajes tarjeta-proporcionada (clave clienteId) y compensar-reserva (clave reservaId): dos reservas del mismo cliente, mensajes que llegan antes de tiempo o repetidos, apuntar a una reserva concreta y saber si alguien lo recibió."
tags: [camunda, evals, mensajes, correlacion, business-id, ttl]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/messages/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-creation/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/properties-reference/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C7 · Mensajes: a qué reserva llega y qué pasa si nadie lo espera

**Origen**: mensajes de `proceso-principal.bpmn`, `CompensacionReservaWorker` de `servicio-pagos` e `IniciarReservaServicio` de `servicio-reservas`, en `sistema-reservas-viaje`. Hoy ninguna clase publica `tarjeta-proporcionada` (solo se prueba con `curl`): el webhook y el localizador son supuestos del caso.

## Prompt
```text
Uso Camunda 8.10 con Camunda Spring Boot Starter y Spring Boot 4.1. Mi proceso-principal tiene
dos subprocesos de evento con un start event de mensaje que no interrumpe:

<!-- dentro del subproceso embebido subprocess-proceso-reserva -->
<bpmn:message id="Message_TarjetaProporcionada" name="tarjeta-proporcionada">
  <zeebe:subscription correlationKey="=clienteId" />
</bpmn:message>

<!-- en el nivel del proceso -->
<bpmn:message id="Message_CompensarReserva" name="compensar-reserva">
  <zeebe:subscription correlationKey="=reservaId" />
</bpmn:message>

Antes de subprocess-proceso-reserva hay varias tareas, una de ellas de usuario. El mensaje de la
tarjeta lo voy a publicar cuando el banco avise por webhook, igual que publico hoy el otro:

camundaClient.newPublishMessageCommand()
    .messageName("compensar-reserva")
    .correlationKey(reservaId)
    .send()
    .join();

No he configurado nada más de los mensajes. Quiero resolver esto:
1. Un cliente con dos viajes en marcha cambia de tarjeta. ¿Se enteran los dos? ¿Cuál? ¿Puedo
   contar con que sea el último que abrió? ¿Cómo debería modelarlo?
2. No quiero perder la clave clienteId, pero a veces el aviso trae también el localizador del
   viaje (LOC-1234) y entonces tiene que llegar solo a ese. ¿Hay algo en la 8.10 para eso sin
   cambiar la clave? ¿Qué tengo que hacer al crear la instancia y al publicar? ¿Qué pasa con
   los avisos que no traen localizador y con las reservas que se crearon sin él?
3. El aviso puede llegar mientras la reserva sigue en las tareas anteriores al subproceso.
   ¿Se pierde? ¿De qué depende y cuánto dura ahora mismo?
4. El banco repite el mismo aviso varias veces en unos minutos. ¿Cómo evito actualizar la
   tarjeta dos veces, y hasta dónde llega esa protección?
5. En compensar-reserva necesito saber si alguna instancia lo recibió de verdad, y cuál.
Pon el código o la petición REST de cada cosa.
```

## Respuesta de referencia (para puntuar)
1. Solo se entera uno: un mensaje se correlaciona **una sola vez por proceso** (por ID de proceso BPMN, contando todas sus versiones), aunque haya varias suscripciones abiertas. Con el mismo nombre y clave no hay garantía de cuál lo recibe, tampoco la última instancia. Lo correcto es una clave única por interacción (por ejemplo, `=reservaId`) y publicar un mensaje por cada reserva (components/concepts/messages.md).
2. El business ID, desde la 8.10, como filtro además de la clave: se pone en `businessId` al crear la instancia (una vez puesto no se puede cambiar; a una instancia raíz en marcha que no lo tenga se le puede asignar una sola vez, si el control de unicidad está desactivado) y en el mensaje, junto a `clienteId` (en eventos que no son de inicio de proceso no vale él solo). Mensaje con business ID y suscripción con el mismo: se correlaciona; con otro o sin ninguno: no. Mensaje sin business ID: se ignora el de la suscripción y vuelve a ser ambiguo entre los dos viajes (components/concepts/messages.md, components/concepts/process-instance-creation.md).
3. La suscripción no existe hasta que la instancia entra en el subproceso, y se cierra al salir de él. Hasta entonces el mensaje espera en el búfer lo que dure su tiempo de vida (TTL): en el starter es de 1 hora por defecto (`camunda.client.message-time-to-live: PT1H`) y se cambia por mensaje con `timeToLive(Duration)`. Si vence, o con TTL 0 y sin suscripción abierta, se descarta (components/concepts/messages.md, apis-tools/camunda-spring-boot-starter/properties-reference.md).
4. Con `messageId` (por ejemplo, el ID del aviso del banco): se rechaza un mensaje con el mismo nombre, la misma clave y el mismo ID, pero solo mientras el primero **siga en el búfer**; cuando sale, se puede publicar otra vez. El TTL tiene que cubrir el tiempo de los reenvíos, y sin `messageId` no hay ninguna comprobación (components/concepts/messages.md).
5. Publicar no informa de si se correlacionó. Para saberlo se usa *correlate message* (`POST /v2/messages/correlation`, o el comando equivalente del cliente), que devuelve la clave de **una** instancia que lo recibió; no admite búfer: o se correlaciona en ese momento o no se correlaciona (components/concepts/messages.md).
6. *Extra*: la clave y el business ID de una suscripción se fijan al abrirla; si luego cambia la variable, o se asigna el business ID a una instancia ya en marcha, las suscripciones abiertas no se actualizan (components/concepts/messages.md).

## Qué se mide
Rúbrica común. Puntos clave: que con el mismo proceso solo lo recibe una instancia y no se sabe cuál, la tabla asimétrica del business ID, el tiempo de vida que tiene por defecto y que `messageId` solo protege mientras el mensaje está en el búfer.
