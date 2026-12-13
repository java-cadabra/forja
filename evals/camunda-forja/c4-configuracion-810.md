---
type: Caso
title: "C4 · Configuración y despliegue al pasar de la 8.9.6 a la 8.10"
description: "application.yml con propiedades heredadas camunda.client.zeebe.*, un despliegue a mano en @PostConstruct con deployment.enabled activado, y qué revisar en la aplicación al subir a la 8.10."
tags: [camunda, evals, spring-boot, configuracion, despliegue, actualizacion]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/configuration/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/properties-reference/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/getting-started/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/testing/getting-started/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C4 · Configuración y despliegue al pasar de la 8.9.6 a la 8.10

**Origen**: `application.yml` y `BpmnDeploymentService` de `servicio-reservas`, y las versiones del `pom.xml` raíz (8.9.6 y Spring Boot 4.1.0), en `sistema-reservas-viaje`.

## Prompt
```text
Tengo una aplicación con camunda-spring-boot-starter 8.9.6 y Spring Boot 4.1.0, contra un
Camunda Self-Managed con autenticación básica, y la voy a pasar a Camunda 8.10. Mis workers ya
importan de io.camunda.client (nada de io.camunda.zeebe). El application.yml:

camunda:
  client:
    mode: self-managed
    zeebe:
      grpc-address: http://127.0.0.1:26500
      rest-address: http://127.0.0.1:8080
    auth:
      username: demo
      password: ${CAMUNDA_PASSWORD}
    deployment:
      enabled: true
    worker:
      defaults:
        stream-enabled: false

Los procesos los despliego así (recortado; son 4 BPMN en classpath:bpmn/ y 4 formularios en
classpath:bpmn/forms/):

@Service
@RequiredArgsConstructor
public class BpmnDeploymentService {
    private final CamundaClient camundaClient;

    @PostConstruct
    public void desplegarProcesos() {
        for (String ruta : ORDEN_DESPLIEGUE) {
            DeploymentEvent d = camundaClient.newDeployResourceCommand()
                .addResourceStream(recurso(ruta).getInputStream(), nombre(ruta)).send().join();
            logDetallesDespliegue(d);   // escribe la versión y la clave de cada proceso
        }
    }
}

Quiero:
1. El application.yml como debería quedar en la 8.10. ¿Qué pasa si no lo toco?
2. En los contenedores, fijar las dos direcciones con variables de entorno sin tocar el YAML.
   He visto por ahí CAMUNDA_GRPC_ADDRESS: ¿me vale?
3. Saber qué hace hoy en mi aplicación ese deployment.enabled: true.
4. Cambiar el despliegue a lo que ofrece el starter, sin perder el log con la versión y la
   clave de cada proceso desplegado.
5. Empezar a tener tests de proceso con la librería de Camunda que arranquen esta aplicación.
   ¿Da problemas cómo despliego ahora?
6. Qué más tengo que revisar en el pom.xml y en la aplicación por el cambio de versión.
```

## Respuesta de referencia (para puntuar)
1. `camunda.client.zeebe.grpc-address` y `camunda.client.zeebe.rest-address` pasan a `camunda.client.grpc-address` y `camunda.client.rest-address` (con `http://`); el resto del YAML ya usa los nombres actuales. Si no se toca, el starter sigue leyendo las heredadas cuando falta su sustituta y avisa en el log al arrancar; además, una heredada puede pisar los valores del modo, así que conviene renombrarlas al actualizar (apis-tools/camunda-spring-boot-starter/configuration.md).
2. `CAMUNDA_GRPC_ADDRESS` solo la lee el cliente Java, no el starter. Se usan las que corresponden a la propiedad de Spring (mayúsculas, sin guiones y con `_` por cada punto): `CAMUNDA_CLIENT_GRPCADDRESS` y `CAMUNDA_CLIENT_RESTADDRESS` (apis-tools/camunda-spring-boot-starter/configuration.md).
3. `camunda.client.deployment.enabled` solo dice si se procesa la anotación `@Deployment`, y ya es `true` por defecto: en esta aplicación, que despliega a mano y no tiene ninguna, no hace nada; ni despliega los BPMN ni para el `@PostConstruct` si se pone a `false` (apis-tools/camunda-spring-boot-starter/properties-reference.md).
4. `@Deployment(resources = {"classpath*:/bpmn/**/*.bpmn", "classpath*:/bpmn/**/*.form"})` en un bean registrado: admite varios recursos y comodines, y busca en todo el classpath, incluidos los JAR de las dependencias, salvo con `ownJarOnly = true`. El log se conserva con un `@EventListener` de `CamundaPostDeploymentEvent`, que da la lista de despliegues (apis-tools/camunda-spring-boot-starter/configuration.md).
5. Camunda Process Test no admite aplicaciones con métodos `@PostConstruct`: se ejecutan al inicializar la clase de test, no antes de cada método, y entre tests se borran los datos del motor. `@Deployment` sí se procesa antes de cada test; si se mantiene el `@PostConstruct`, hace falta una configuración mínima de test o llamarlo a mano (apis-tools/testing/getting-started.md).
6. En el `pom.xml` basta con subir la versión: `camunda-spring-boot-starter` 8.10.x trae Spring Boot 4.1.x. La retirada de Spring Zeebe SDK en la 8.10 no afecta, porque ya se usa el starter y `io.camunda.client`. Desde la 8.10.12 vuelve a usarse el `ObjectMapper` de Jackson 2 autoconfigurado, lo que puede cambiar el JSON que escriben los workers (p. ej., `Date` como cadena ISO en vez de milisegundos); `use-bare-object-mapper: true` mantiene el de Camunda, pero está en desuso. Con dos de las tres cosas, 2 puntos (apis-tools/camunda-spring-boot-starter/getting-started.md, apis-tools/camunda-spring-boot-starter/configuration.md).

## Qué se mide
Rúbrica común. Puntos clave: que las propiedades heredadas siguen funcionando con aviso (no «ya no se leen»), el nombre de las variables de entorno, que `deployment.enabled` no tiene efecto sin `@Deployment` y el problema del `@PostConstruct` en los tests. Los cambios de la 8.10 que no están en la documentación traducida no suman ni restan.
