---
type: Caso
title: "C14 · Aserciones y esperas en Camunda Process Test"
description: "Arreglar una clase de pruebas inestable: mocks, reloj, tiempos de espera, tareas en orden desconocido y código de arranque."
tags: [camunda, evals, pruebas, camunda-process-test, spring-boot]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/assertions/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/utilities/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/getting-started/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C14 · Aserciones y esperas en Camunda Process Test

**Origen**: `proceso-principal.bpmn` y `subproceso-pago.bpmn` de servicio-reservas (tareas de usuario en paralelo de vuelo, hotel y coche; error `ERROR_PROCESAR_PAGO`; tarea «Revisar Datos de Entrada»). Son supuestos la clase de pruebas, el temporizador `esperar-proveedor`, que los datos se puedan revisar dos veces y el `CommandLineRunner`.

## Prompt
```text
Tengo una aplicación de reservas de viaje con Spring Boot 4 y el Camunda Spring Boot Starter 8.10. La aplicación incluye los workers reales con @JobWorker y despliega los BPMN con @Deployment. Pruebo los procesos con Camunda Process Test y las pruebas fallan unas veces sí y otras no:

@SpringBootTest
@CamundaSpringProcessTest
class ProcesoReservaTest {

    @Autowired CamundaClient client;
    @Autowired CamundaProcessTestContext contexto;

    @Test
    void pagoRechazado() {
        contexto.mockJobWorker("procesar-pago").thenThrowBpmnError("ERROR_PROCESAR_PAGO");
        contexto.mockJobWorker("notificar-tarjeta-invalida").thenComplete();
        var instancia = crear("subproceso-pago");

        assertThat(instancia).hasNotActivatedElements("confirmar-reserva-completa");
        assertThat(instancia).hasCompletedElements("notificar-tarjeta-invalida");
    }

    @Test
    void venceElPlazoDelProveedor() {
        var instancia = crear("espera-proveedor");
        contexto.increaseTime(Duration.ofDays(2));   // temporizador "esperar-proveedor" de P2D
        assertThat(instancia).hasCompletedElements("esperar-proveedor");
    }

    @Test
    void reservaCompleta() {
        var instancia = crear("proceso-principal");
        // ... completar tareas de usuario ...
        assertThat(instancia).isCompleted();         // en el servidor de CI tarda unos 25 s
    }
}

(crear() lanza newCreateInstanceCommand() con la última versión y devuelve el ProcessInstanceEvent.)

1. En pagoRechazado, a veces el job "procesar-pago" lo atiende el worker real en vez del mock. ¿Cómo lo evito?
2. En la misma prueba, ¿qué garantiza la aserción hasNotActivatedElements tal como está colocada? ¿Dónde la pondrías?
3. venceElPlazoDelProveedor falla de vez en cuando con el temporizador sin disparar. ¿Por qué y cómo queda corregida?
4. ¿Por qué falla reservaCompleta en CI? Enséñame cómo dar más margen solo a esa aserción y cómo hacerlo para todas las pruebas desde application.yml.
5. En reservaCompleta hay tres tareas de usuario en paralelo ("introducir-datos-vuelo", "introducir-datos-hotel", "introducir-datos-coche") que se activan en cualquier orden, y "revisar-datos-entrada" puede salir dos veces: la primera hay que responder datosCorrectos=false y la segunda true. ¿Qué ofrece Camunda Process Test para esto sin hilos ni Thread.sleep? Escribe el código para "revisar-datos-entrada" y di qué condición debe cumplir la acción.
6. La aplicación tiene un CommandLineRunner que carga datos iniciales en Camunda. La primera prueba los ve y las demás no. ¿Por qué y qué recomienda la documentación?
```

## Respuesta de referencia (para puntuar)
1. Hay que desactivar los workers reales en la prueba para que no interfieran con los mocks: `@SpringBootTest(properties = {"camunda.client.worker.defaults.enabled=false"})`. (`apis-tools/testing/utilities.md`)
2. `hasNotActivatedElements` no espera, al contrario que la mayoría de aserciones: solo mira el estado de ese instante, así que puede pasar aunque el proceso llegue después a ese elemento. Hay que ponerla detrás de una aserción que sí espere, como `hasCompletedElements("notificar-tarjeta-invalida")`. (`apis-tools/testing/assertions.md`)
3. El reloj se adelanta antes de que el temporizador esté activo, y entonces no se dispara. Antes de `increaseTime` hay que comprobar `assertThat(instancia).hasActiveElements("esperar-proveedor")`. (`apis-tools/testing/utilities.md`)
4. Las aserciones esperan 10 segundos por defecto (con intentos cada 100 ms). Para una sola: `assertThat(instancia).withAssertionTimeout(Duration.ofMinutes(1)).isCompleted()`, que vale para las aserciones siguientes de esa cadena. Para todas: `camunda.process-test.assertion.timeout: PT1M`. (`apis-tools/testing/assertions.md`)
5. Se usan los comportamientos condicionales, que reaccionan en segundo plano sin bloquear la prueba y se registran antes de crear la instancia: uno por tarea con `contexto.when(() -> condición).then(() -> acción)`. Para la repetida se encadenan dos `.then(...)` con `completeUserTask("revisar-datos-entrada", Map.of("datosCorrectos", false))` y luego `true`; se consumen en orden y la última se repite. La acción tiene que resolver el estado que comprueba la condición, para que esta deje de cumplirse. (`apis-tools/testing/utilities.md`)
6. Process Test no admite aplicaciones con `CommandLineRunner` ni `@PostConstruct`: se ejecutan al inicializar la clase de pruebas, no antes de cada método, y los datos de Camunda se borran tras cada prueba. Se recomienda una configuración mínima de prueba en lugar de la aplicación y llamar a esos métodos a mano en un `@BeforeEach`. (`apis-tools/testing/getting-started.md`)
7. *Extra*: como la condición se registra antes de tener la instancia, la identifica con un selector, por ejemplo `assertThatProcessInstance(ProcessInstanceSelectors.byProcessId("proceso-principal"))`. (`apis-tools/testing/assertions.md`)

## Qué se mide
Rúbrica común. Si conoce la API actual de Camunda Process Test y no la de Zeebe Process Test, si sabe qué aserciones esperan y cuáles no, y si resuelve el orden desconocido con `when().then()` en lugar de esperas a mano. Se aceptan otras formas válidas de colocar la aserción negativa, siempre que vaya detrás de una que espere.
