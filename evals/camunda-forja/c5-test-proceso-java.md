---
type: Caso
title: "C5 · Tests en Java del proceso de pago"
description: "Tests de subproceso-pago.bpmn con Camunda Process Test: camino feliz con el mismo tipo de job en dos tareas, error de pago que acaba en un end event de error, y un temporizador sin esperar de verdad."
tags: [camunda, evals, testing, camunda-process-test, mocks, reloj]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/getting-started/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/utilities/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/assertions/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/incidents/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/configuration/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C5 · Tests en Java del proceso de pago

**Origen**: `subproceso-pago.bpmn` de `servicio-reservas`, en `sistema-reservas-viaje`. El proceso real no tiene temporizador: el de 30 minutos es un añadido del caso para poder medir el reloj.

## Prompt
```text
Uso Camunda 8.10 con Camunda Spring Boot Starter y Spring Boot 4.1, JUnit 5. Quiero probar este
proceso (recortado), que está en src/main/resources/bpmn/subproceso-pago.bpmn de mi aplicación:

<bpmn:process id="subproceso-pago" isExecutable="true">
  pago-inicio -> procesar-pago -> confirmar-reserva-completa -> actualizar-estado-confirmado
              -> resetear-cliente-activo -> fin-reserva-exitosa

  Tipos de job de las service tasks:
    procesar-pago                  type="procesar-pago" retries="3"
    confirmar-reserva-completa     type="confirmar-reserva"
    actualizar-estado-confirmado   type="actualizar-estado-cliente"  (entrada nuevoEstado="RESERVA_CONFIRMADA")
    resetear-cliente-activo        type="actualizar-estado-cliente"  (entrada nuevoEstado="ACTIVO")
    revertir-estado-cliente        type="revertir-estado-cliente"
    marcar-reserva-advertencia     type="marcar-reserva-advertencia"
    notificar-tarjeta-invalida     type="notificar-tarjeta-invalida"   (send task)

  Boundary event de error en procesar-pago, errorCode="ERROR_PROCESAR_PAGO":
    -> notificar-tarjeta-invalida -> fin-reserva-no-completada
       (end event de error, errorCode="ERROR_PAGO_FALLIDO")

  Boundary event de temporizador, que acabo de añadir, en confirmar-reserva-completa
  (id="timer-sin-confirmacion", interrumpe, PT30M):
    -> revertir-estado-cliente -> marcar-reserva-advertencia -> fin-reserva-con-advertencia
</bpmn:process>

En producción lo llama proceso-principal con una call activity que tiene un boundary event de
error. La aplicación tiene sus propios @JobWorker y una clase que despliega los BPMN en un
método @PostConstruct. Todavía no hay ningún test de proceso.

Escribe la clase de test, con la dependencia y la configuración que haga falta, para probar el
proceso de pago solo (sin proceso-principal) y sin ejecutar mis workers de verdad:
1. Camino feliz: termina bien, en orden, con pagoRealizado=true y con las dos llamadas a
   actualizar-estado-cliente, cada una con su nuevoEstado.
2. El pago falla por negocio. Dime también en qué estado queda la instancia al final.
3. Nadie confirma en 30 minutos. El test no puede tardar 30 minutos.
Sin Thread.sleep. Explica lo que no sea evidente.
```

## Respuesta de referencia (para puntuar)
1. Dependencia `io.camunda:camunda-process-test-spring` (ámbito `test`) y clase con `@SpringBootTest` y `@CamundaSpringProcessTest`; el runtime por defecto usa Testcontainers y necesita Docker. Como CPT no admite `@PostConstruct`, se usa una aplicación de test mínima o se invoca a mano, y el BPMN se despliega antes de cada test con `@TestDeployment(resources = "bpmn/subproceso-pago.bpmn")` o `@Deployment` (apis-tools/testing/getting-started.md).
2. Mocks con `processTestContext.mockJobWorker("tipo").thenComplete(variables)`, uno por **tipo de job** y antes de crear la instancia, con los workers reales desactivados (`camunda.client.worker.defaults.enabled=false`, o sin incluirlos en la aplicación de test) para que no compitan (apis-tools/testing/utilities.md).
3. Un solo mock de `actualizar-estado-cliente` atiende las dos tareas. Se guarda el `JobWorkerMock` y se comprueba `getInvocations()` igual a 2 y, con `getActivatedJobs()`, el `nuevoEstado` de cada uno (apis-tools/testing/utilities.md).
4. Fallo de negocio: `mockJobWorker("procesar-pago").thenThrowBpmnError("ERROR_PROCESAR_PAGO", …)`, con el mismo código que el boundary event. Al ejecutarse solo, nadie captura `ERROR_PAGO_FALLIDO`, y un error BPMN sin capturar crea una **incidencia**: se comprueba `hasActiveIncidents()` (y `hasCompletedElements("notificar-tarjeta-invalida")`), no `isCompleted()`. Para verlo terminar hay que probarlo desde un proceso padre que lo capture (apis-tools/testing/utilities.md, components/concepts/incidents.md, apis-tools/testing/assertions.md).
5. Temporizador: no se pone mock a `confirmar-reserva`; primero `assertThat(instancia).hasActiveElements("confirmar-reserva-completa")` y después `processTestContext.increaseTime(Duration.ofMinutes(30))` (o algo más). Sin esa aserción previa, el reloj puede adelantarse antes de que el temporizador esté activo y no saltaría. CPT devuelve el reloj a su sitio después de cada test (apis-tools/testing/utilities.md, apis-tools/testing/getting-started.md).
6. Las aserciones de `CamundaAssert` esperan solas (10 segundos por defecto), por eso sobran los `sleep`: `isCompleted()`, `hasCompletedElementsInOrder(…)` y `hasVariable("pagoRealizado", true)`. La excepción es `hasNotActivatedElements`, que **no espera**: va después de otra que ya haya esperado (apis-tools/testing/assertions.md).

## Qué se mide
Rúbrica común. Puntos clave: la incidencia al final del camino de error, un mock por tipo y no por tarea, y la aserción antes de mover el reloj. Se admite `CamundaAssert.assertThat` con o sin import estático.
