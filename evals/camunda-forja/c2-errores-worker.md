---
type: Caso
title: "C2 · Error de negocio o fallo técnico en un worker"
description: "ReservaVueloWorker convierte cualquier excepción en un error BPMN y lanza la compensación por un corte de red. Separar los errores, reintentar con una espera creciente y dejar la reserva parada cuando se agoten los reintentos."
tags: [camunda, evals, job-worker, errores, reintentos, incidencias]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/configuration/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/properties-reference/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/job-workers/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/incidents/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C2 · Error de negocio o fallo técnico en un worker

**Origen**: `ReservaVueloWorker` de `servicio-reservas` y el subproceso de evento `subproceso-manejo-errores` de `proceso-principal.bpmn`, en `sistema-reservas-viaje`. El proveedor real y las dos excepciones del enunciado (`VueloCompletoException` y `ProveedorNoDisponibleException`) son supuestos del caso.

## Prompt
```text
Uso Camunda 8.10 con Camunda Spring Boot Starter y Spring Boot 4.1. Este worker reserva un
vuelo llamando a un proveedor externo (recortado):

@JobWorker(type = "reservar-vuelo", autoComplete = true)
public Map<String, Object> reservarVuelo(ActivatedJob job) {
    try {
        ReservarVueloDTO dto = mapearADTO(job.getVariablesAsMap());
        ReservaVueloRespuestaDTO r = reservarVueloCasoUso.ejecutar(dto);
        return Map.of("reservaVueloId", r.reservaId(),
                      "precioVueloFinal", r.precio().doubleValue());
    } catch (IllegalArgumentException e) {
        throw BpmnError.bpmnError("ERROR_VALIDACION_VUELO", e.getMessage(),
                Map.of("motivoFallo", e.getMessage()));
    } catch (Exception e) {
        throw BpmnError.bpmnError("ERROR_RESERVA_VUELO", e.getMessage(),
                Map.of("motivoFallo", e.getMessage()));
    }
}

En el BPMN la tarea es:

<bpmn:serviceTask id="reservar-vuelo" name="Reservar Vuelo">
  <bpmn:extensionElements>
    <zeebe:taskDefinition type="reservar-vuelo" retries="3" />
  </bpmn:extensionElements>
</bpmn:serviceTask>

y está dentro de un subproceso con un subproceso de evento de error que captura cualquier
código, compensa vuelo, hotel y coche y termina la reserva como fallida.

Problema: si el proveedor se cae medio minuto, se cancela el viaje entero aunque hotel y
coche estuvieran bien, y nunca veo que se use el retries="3".

Quiero:
- que "datos no válidos" y "vuelo completo" (VueloCompletoException) sigan yendo a la
  compensación;
- que un fallo del proveedor (ProveedorNoDisponibleException) se reintente esperando 30
  segundos la primera vez y 2 minutos la segunda;
- que, si tampoco así funciona, la reserva se quede parada para que la mire una persona, que
  debe poder ver en Operate el código de respuesta del proveedor, y luego seguir desde ahí;
- que cualquier otra excepción que no haya previsto tampoco cancele el viaje, y que no se
  reintente de golpe.

Escribe el worker, di qué configuras fuera del código y explica qué pasa en cada caso: cuántas
veces se intenta, qué ve quien lo revisa y qué tiene que hacer para continuar.
```

## Respuesta de referencia (para puntuar)
1. El error BPMN es solo para problemas de negocio que el modelo sabe tratar: `CamundaError.bpmnError(código, mensaje, …)` (o `BpmnError`) para datos no válidos y vuelo completo. Con el `catch (Exception)` de ahora el job no llega a fallar, sino que lanza un error BPMN; por eso no se gastan reintentos. Hay que quitarlo (apis-tools/camunda-spring-boot-starter/configuration.md).
2. El fallo del proveedor se señala haciendo fallar el job de forma controlada: `throw CamundaError.jobError(mensaje, variables, retries, retryBackoff, causa)`; con `retries` a `null` se usa `job.getRetries() - 1` (apis-tools/camunda-spring-boot-starter/configuration.md).
3. La espera creciente se da con una `Function<Integer, Duration>` como `retryBackoff`, cuyo argumento es el número de reintentos **que se va a enviar** (los que quedan), no el intento actual: con `retries="3"`, 2 → 30 s y 1 → 2 min. También vale calcular la `Duration` a mano con `job.getRetries() - 1` (apis-tools/camunda-spring-boot-starter/configuration.md).
4. Cualquier otra excepción que salga del método también hace fallar el job y descuenta un reintento, pero con una espera de 0 por defecto (se reintenta al momento): para evitarlo se configura `@JobWorker(retryBackoff = 10000L)` (milisegundos) o `camunda.client.worker.override.reservar-vuelo.retry-backoff: PT10S` (o en `worker.defaults`) (apis-tools/camunda-spring-boot-starter/configuration.md, apis-tools/camunda-spring-boot-starter/properties-reference.md).
5. Con `retries="3"` hay tres intentos; cuando quedan 0 se crea una **incidencia** y el job no se reintenta hasta que se resuelva. Para seguir: arreglar la causa, aumentar los reintentos del job y marcar la incidencia como resuelta, en Operate o con `newUpdateRetriesCommand` y `newResolveIncidentCommand` (components/concepts/job-workers.md, components/concepts/incidents.md).
6. El código de respuesta del proveedor se manda en las `variables` del `jobError`: al **fallar** un job, las variables se crean solo en el ámbito local de la tarea (se ven al analizar la incidencia y no ensucian el proceso), a diferencia de las de un job completado, que se propagan a los ámbitos superiores (components/concepts/job-workers.md).

## Qué se mide
Rúbrica común. Puntos clave: no convertir los fallos técnicos en errores BPMN, qué recibe la función de la espera, que sin configurarlo se reintenta al momento y que la incidencia necesita reintentos antes de resolverse.
