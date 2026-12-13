---
type: Caso
title: "C6 · Casos de test en JSON y elección del runtime"
description: "Casos de test en JSON para subproceso-gestion-cliente.bpmn (cliente válido, no encontrado y tarjeta rechazada), la clase que los ejecuta y qué runtime usar en el portátil y en la integración continua."
tags: [camunda, evals, testing, camunda-process-test, json, runtime]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/json-test-cases/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/configuration/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/utilities/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/incidents/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/variables/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C6 · Casos de test en JSON y elección del runtime

**Origen**: `subproceso-gestion-cliente.bpmn` de `servicio-reservas` y `docker-compose-camunda.yml`, en `sistema-reservas-viaje`.

## Prompt
```text
Uso Camunda 8.10 con Camunda Spring Boot Starter y Spring Boot 4.1, JUnit 5. He leído que los
tests de proceso de Camunda se pueden escribir en JSON, y quiero que los mantenga también una
analista que no programa. El proceso (recortado):

<bpmn:process id="subproceso-gestion-cliente" isExecutable="true">
  gestion-cliente-inicio -> obtener-datos-cliente -> gateway-cliente-encontrado
    [=clienteObtenido = true]  -> validar-tarjeta-credito -> actualizar-estado-en-proceso
                               -> fin-cliente-validado
    [=clienteObtenido = false] -> evento-cliente-no-encontrado
                                  (end event de error, ERROR_CLIENTE_NO_ENCONTRADO)
  Boundary event de error en validar-tarjeta-credito (ERROR_TARJETA_INVALIDA)
                               -> evento-tarjeta-invalida
                                  (end event de error, ERROR_TARJETA_INVALIDA)

  Tipos de job: obtener-datos-cliente, validar-tarjeta-credito y, en
  actualizar-estado-en-proceso, actualizar-estado-cliente con estas entradas:
    <zeebe:input source="=clienteId" target="clienteId" />
    <zeebe:input source="=reservaId" target="reservaId" />
    <zeebe:input source="=&#34;EN_PROCESO_RESERVA&#34;" target="nuevoEstado" />
</bpmn:process>

El proceso se crea con clienteId y reservaId. Quiero probarlo solo, sin mis workers reales:
1. Cliente con tarjeta válida: termina bien, pasa por las tareas en orden y a la tarea
   actualizar-estado-en-proceso le llega nuevoEstado=EN_PROCESO_RESERVA.
2. Cliente que no existe (el worker real no lanza ningún error: devuelve
   clienteObtenido=false).
3. Tarjeta rechazada.
Escribe el archivo JSON completo con los tres casos, dime dónde va y escribe la clase Java que
lo ejecuta. En los casos 2 y 3 dime qué estado final compruebas y por qué.

Además, dudas sobre contra qué se ejecutan:
- En mi portátil ya tengo levantado un Camunda con docker compose (API en 8080, gestión en
  9600), con reservas de prueba que uso a diario. ¿Apunto los tests ahí para ir más rápido?
- En la integración continua hay Docker. ¿Qué uso allí?
- Tendré unas 15 clases de test con la misma configuración: ¿cómo evito que arranque un motor
  por cada una?
```

## Respuesta de referencia (para puntuar)
1. El JSON va en `src/test/resources/test-cases/` (el directorio por defecto es `/test-cases`), con `"$schema": "https://camunda.com/json-schema/cpt-test-cases/8.10/schema.json"` (misma versión que CPT) y `testCases`, cada uno con `name`, `description` e `instructions`. Lo ejecuta un `@ParameterizedTest` con `@TestCaseSource` y `testCaseRunner.run(testCase)`, dentro de una clase `@SpringBootTest` y `@CamundaSpringProcessTest` (apis-tools/testing/json-test-cases.md).
2. Caso 1: `MOCK_JOB_WORKER_COMPLETE_JOB` por cada `jobType` antes de `CREATE_PROCESS_INSTANCE` (con `processDefinitionSelector.processDefinitionId` y `variables`); después, `ASSERT_PROCESS_INSTANCE` con `state: IS_COMPLETED` y `ASSERT_ELEMENT_INSTANCES` con `elementSelectors` y `state: IS_COMPLETED_IN_ORDER` (apis-tools/testing/json-test-cases.md).
3. `nuevoEstado` es una variable **local** de la tarea, porque la crea un input mapping: se comprueba con `ASSERT_VARIABLES` (o `ASSERT_VARIABLE`) y un `elementSelector` con `elementId: actualizar-estado-en-proceso`, además del `processInstanceSelector` (apis-tools/testing/json-test-cases.md, components/concepts/variables.md).
4. Casos 2 y 3: en el 2 el mock **completa** con `clienteObtenido: false`; en el 3, `MOCK_JOB_WORKER_THROW_BPMN_ERROR` con `jobType` y `errorCode: ERROR_TARJETA_INVALIDA`. Los dos acaban en un end event de error que nadie captura, porque el proceso se ejecuta solo: eso crea una incidencia, así que se comprueba `hasActiveIncidents: true` y no `IS_COMPLETED` (apis-tools/testing/json-test-cases.md, components/concepts/incidents.md).
5. No apuntar al Camunda de diario: CPT **borra todos los datos** del runtime después de cada test (`CLUSTER_PURGE`), también en uno remoto. Un runtime remoto (`camunda.process-test.runtime-mode: remote`) tiene sentido sin Docker o para depurar, en un motor aparte, de la misma versión que CPT o posterior, con el puerto 9600 accesible y `zeebe.clock.controlled: true` para mover el reloj (apis-tools/testing/configuration.md).
6. En la integración continua, el runtime por defecto: Testcontainers, aislado y reproducible, con la imagen de Camunda de la misma versión que el módulo. Para no arrancar un motor por clase, `camunda.process-test.runtime-mode: shared`; todas comparten configuración, y la clase que necesite otra vuelve a `managed` (apis-tools/testing/configuration.md).
7. *Extra*: el formato es el mismo que el de los archivos del modo Test de Camunda Hub, así que la analista puede editar allí los mismos casos (apis-tools/testing/json-test-cases.md).

## Qué se mide
Rúbrica común. Puntos clave: los nombres exactos de las instrucciones y de sus campos, la variable local, el estado final de los casos de error y que un runtime remoto pierde sus datos.
