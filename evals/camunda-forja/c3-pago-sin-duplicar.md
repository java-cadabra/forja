---
type: Caso
title: "C3 · Un pago que no se cobre dos veces"
description: "PagoWorker con una pasarela lenta: qué pasa cuando vence el tiempo del job, por qué puede haber dos workers con el mismo, qué cambia con job streaming y qué protege (y qué no) frente a la respuesta tardía del primero."
tags: [camunda, evals, job-worker, timeout, idempotencia, streaming, lease]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/job-workers/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/java-client/job-worker/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/configuration/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/properties-reference/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C3 · Un pago que no se cobre dos veces

**Origen**: `PagoWorker` y `ProcesarPagoServicio` de `servicio-pagos`, y `stream-enabled` en su `application.yml`, en `sistema-reservas-viaje`. La pasarela real y sus 7 minutos son un supuesto del caso: la del proyecto es simulada.

## Prompt
```text
Uso Camunda 8.10 con Camunda Spring Boot Starter y Spring Boot 4.1. El worker que cobra el
viaje es este (recortado), y lo tendré en dos instancias de servicio-pagos:

@JobWorker(type = "procesar-pago")
public Map<String, Object> procesarPago(ActivatedJob job) {
    ...
    Pago pago = procesarPagoUseCase.procesarPago(reservaId, clienteId, monto);
    return Map.of("pagoRealizado", true, "numeroTransaccion", pago.getNumeroTransaccion());
}

y el caso de uso:

@Transactional
public Pago procesarPago(String reservaId, String clienteId, Double monto) {
    if (repositorio.existePorReservaViajeId(reservaId)) {
        return repositorio.buscarPorReservaViajeId(reservaId).orElseThrow();
    }
    Pago pago = ...;
    pago.procesar();              // aquí irá la llamada a la pasarela de pago
    return repositorio.guardar(pago);
}

La tarea tiene retries="3" y no he configurado nada más del worker. Hasta ahora la pasarela
era simulada; la real a veces tarda 6 o 7 minutos en contestar. Dudas:

1. ¿Qué pasa exactamente con el job si la pasarela tarda 7 minutos? ¿Gasta un reintento?
   ¿Qué le ocurre a cada una de las dos instancias cuando termina?
2. ¿Me basta con el existePorReservaViajeId para no cobrar dos veces?
3. ¿Dónde y cómo cambio ese tiempo? ¿Y si no sé de antemano cuánto va a tardar?
4. En mi application.yml tengo camunda.client.worker.defaults.stream-enabled: false. ¿Qué
   gano si lo pongo a true? ¿Necesita algo especial? ¿Arregla lo de los duplicados?
5. Si el primer intento contesta tarde con un número de transacción viejo, no quiero que se
   dé por bueno cuando ya hay otro intento en marcha. ¿Hay algo en la 8.10 para eso? ¿Cómo se
   activa, qué recibe el que llega tarde y me evita cobrar dos veces?
6. Si lo activo, ¿puedo desplegarlo primero en una sola instancia, o volver a la versión
   anterior si algo va mal?
```

## Respuesta de referencia (para puntuar)
1. El tiempo del job es de 5 minutos por defecto (`PT5M`). Si vence sin que se complete ni falle, Zeebe reasigna el job a otro worker **sin gastar reintentos**, así que puede haber dos workers con el mismo job a la vez; solo uno lo completa y el comando del otro se rechaza con `NOT FOUND` (apis-tools/camunda-spring-boot-starter/properties-reference.md, components/concepts/job-workers.md).
2. La entrega es «al menos una vez», y el código del worker **tiene que ser idempotente**. Comprobar y luego guardar no basta si los dos trabajan a la vez (ninguno ve aún el pago del otro): hace falta algo que funcione con ejecuciones simultáneas, como una clave de idempotencia en la pasarela o un registro único por reserva antes de cobrar. Vale cualquier mecanismo correcto (components/concepts/job-workers.md).
3. Se cambia con `@JobWorker(timeout = 600000)` (milisegundos) o con `camunda.client.worker.override.procesar-pago.timeout: PT10M` (ISO 8601). Si no se sabe la duración, se actualiza el tiempo con el job en marcha (`UpdateJobTimeout`): el valor es la **nueva duración contada desde ahora**, no lo que se suma, y hay que hacerlo con margen (apis-tools/camunda-spring-boot-starter/configuration.md, components/concepts/job-workers.md).
4. Con job streaming los jobs se envían al worker sin esperar al polling y baja la latencia; necesita la API de Zeebe por gRPC (no REST) y el worker sigue haciendo polling de vez en cuando. No arregla los duplicados: el job sigue teniendo su tiempo y, si vence, se vuelve a entregar (components/concepts/job-workers.md, apis-tools/java-client/job-worker.md).
5. El leasing de jobs (*job leasing*): `withLease(true)` en el cliente Java o `camunda.client.worker.override.procesar-pago.with-lease: true` (o en `defaults`) en el starter. Cada activación recibe un token propio, y completar, fallar o lanzar un error con uno caducado se rechaza con `INVALID_STATE`: es lo esperado, no se reintenta. Protege los comandos que llegan a Camunda, no el cobro en la pasarela: la idempotencia sigue haciendo falta (components/concepts/job-workers.md, apis-tools/camunda-spring-boot-starter/properties-reference.md).
6. El lease es **permanente** para el job: los workers sin lease del mismo tipo ya no lo reciben nunca, sin error ni incidencia. Mezclar instancias solo vale como transición; antes de volver atrás hay que vaciar los jobs con lease y, si se quedan atascados, levantar un worker con lease o modificar la instancia de proceso para terminar y reactivar la tarea (components/concepts/job-workers.md).

## Qué se mide
Rúbrica común. Puntos clave: que el vencimiento no gasta reintentos, que ni el streaming ni el lease evitan por sí solos el segundo cobro, y que el lease no se puede quitar de un job. No se puntúa si el lease se aplica también con streaming: la página de conceptos dice que sí y la referencia de propiedades del starter, que solo al polling.
