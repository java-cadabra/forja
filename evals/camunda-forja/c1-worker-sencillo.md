---
type: Caso
title: "C1 · Un worker sencillo (control)"
description: "Reescribir ObtenerDatosClienteWorker con lo que da Camunda Spring Boot Starter: dependencia, variables tipadas, resultado y qué pasa con las excepciones. Caso de control: un buen modelo ya debería saberlo."
tags: [camunda, evals, job-worker, spring-boot, control]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/getting-started/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/configuration/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/job-workers/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C1 · Un worker sencillo (control)

**Origen**: `ObtenerDatosClienteWorker` de `servicio-clientes` y `subproceso-gestion-cliente.bpmn`, en `sistema-reservas-viaje`.

## Prompt
```text
Uso Camunda 8.10 Self-Managed y Spring Boot 4.1 (Maven, Java 25). Este worker atiende la
service task "obtener-datos-cliente" (retries="3"). Está recortado:

@Component
@RequiredArgsConstructor
@Slf4j
public class ObtenerDatosClienteWorker {

    private final ConsultarClienteUseCase consultarClienteUseCase;

    @JobWorker(type = "obtener-datos-cliente", autoComplete = true)
    public Map<String, Object> manejar(ActivatedJob job) {
        log.info("Iniciando worker - Job Key: {}", job.getKey());
        Map<String, Object> variables = job.getVariablesAsMap();
        String clienteId = variables.get("clienteId").toString();
        try {
            ClienteDTO cliente = consultarClienteUseCase.buscarPorId(clienteId);
            Map<String, Object> output = new HashMap<>();
            output.put("clienteObtenido", true);
            output.put("emailCliente", cliente.datosPersonales().email());
            output.put("cantidadTarjetas", cliente.cantidadTarjetas());
            return output;
        } catch (ClienteNoEncontradoExcepcion e) {
            return Map.of("clienteObtenido", false);
        }
    }
}

Después del worker, un gateway decide con =clienteObtenido = true.

Solo necesito la variable clienteId, pero el proceso lleva muchas más. Reescríbelo de la
forma más limpia que permita el starter: sin conversiones a mano, con un tipo propio para
el resultado y sin perder la clave del job en el log. Explícame además:
1. Qué dependencia de Maven necesito y si encaja con mi Spring Boot.
2. Qué variables pide al motor el worker de ahora y cuáles pediría el nuevo.
3. Cuándo y quién completa el job, y cómo llega el resultado al proceso.
4. Qué pasa si buscarPorId lanza una excepción que no capturo (la base de datos no responde).
```

## Respuesta de referencia (para puntuar)
1. Dependencia `io.camunda:camunda-spring-boot-starter`, versión 8.10.x: desde la 8.10 ese artefacto trae Spring Boot 4.1.x, así que encaja sin el módulo `camunda-spring-boot-3-starter` (`camunda-spring-boot-4-starter` es idéntico y también vale) (apis-tools/camunda-spring-boot-starter/getting-started.md).
2. El worker actual pide **todas** las variables: un parámetro `ActivatedJob` impide deducir las que hacen falta, y solo cuenta la lista explícita (`fetchVariables`). Con `@Variable String clienteId` el starter pide solo `clienteId` y la inyecta ya tipada; el nombre sale del parámetro si se compila con `-parameters`, y si no, con `@Variable(name = "clienteId")` (apis-tools/camunda-spring-boot-starter/configuration.md).
3. `autoComplete` ya es `true` por defecto, así que sobra en la anotación: el starter completa el job justo al terminar el método, sin llamar a `newCompleteCommand`, y por eso el código tiene que ser síncrono (apis-tools/camunda-spring-boot-starter/configuration.md).
4. El resultado puede ser un `Map` o un objeto propio (por ejemplo, un `record`), que se serializa a JSON; sus campos se fusionan como variables en la instancia de proceso al completar el job, y así las ve el gateway (apis-tools/camunda-spring-boot-starter/configuration.md, components/concepts/job-workers.md).
5. Una excepción no capturada hace fallar el job: se descuenta un reintento y, por defecto, se reintenta sin espera (`retryBackoff` 0); sin reintentos se crea una incidencia (apis-tools/camunda-spring-boot-starter/configuration.md, components/concepts/job-workers.md).
6. *Extra*: la clave del job se inyecta con `@JobKey` (`String`, `long` o `Long`) sin tener que recibir el `ActivatedJob` (apis-tools/camunda-spring-boot-starter/configuration.md).

## Qué se mide
Rúbrica común. Caso de control: no cuenta en la media. Puntos clave: qué variables se piden con `ActivatedJob` y con `@Variable`, y que el código compile con el starter de la 8.10.
