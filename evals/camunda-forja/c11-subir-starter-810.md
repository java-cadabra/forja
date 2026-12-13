---
type: Caso
title: "C11 · Subir servicio-pagos al starter 8.10"
description: "Pasar una aplicación con Spring Boot 3.5 y propiedades antiguas al Camunda Spring Boot Starter 8.10 sin que los workers dejen de funcionar."
tags: [camunda, evals, spring-boot, migracion, configuracion]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/getting-started/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/configuration/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/properties-reference/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C11 · Subir servicio-pagos al starter 8.10

**Origen**: `application.yml` y `pom.xml` de sistema-reservas-viaje, que todavía usa `camunda.client.zeebe.grpc-address` y `rest-address`. Son supuestos que el servicio siga en Spring Boot 3.5 con el SDK 8.7 (el proyecto real usa Spring Boot 4.1 y el starter 8.9), la autenticación OIDC, las demás propiedades antiguas, las métricas y la variable de tipo fecha.

## Prompt
```text
Tengo un servicio de pagos (Java 21, Spring Boot 3.5, Maven, Actuator con métricas de Micrometer) que usa el antiguo SDK de Spring Zeebe 8.7 contra un clúster Self-Managed. Voy a subir el clúster y la aplicación a Camunda 8.10.12. Este es el application.yml actual:

zeebe:
  client:
    security:
      plaintext: true
camunda:
  client:
    mode: self-managed
    zeebe:
      grpc-address: http://zeebe:26500
      rest-address: http://zeebe:8080
      defaults:
        max-jobs-active: 16
      override:
        procesar-pago:
          timeout: PT2M

Las credenciales OIDC llegan al contenedor en las variables de entorno CAMUNDA_CLIENT_ID y CAMUNDA_CLIENT_SECRET.

1. ¿Qué dependencia de Maven pongo si de momento me quedo en Spring Boot 3.5? ¿Y cuál cuando pase a Spring Boot 4?
2. En una prueba con Spring Boot 3.5 el servicio arranca y los jobs se activan, pero el método del worker no se ejecuta nunca, los jobs caducan y se vuelven a activar, y no hay ningún error en el log. ¿Cuál puede ser la causa y cómo se arregla en el pom.xml?
3. Reescribe el application.yml con las propiedades actuales.
4. Si no me da tiempo a cambiar el YAML antes de subir, ¿seguirá leyéndose el antiguo? ¿Qué riesgo tiene?
5. ¿Sirven las variables de entorno de las credenciales tal como están?
6. El worker devuelve un java.util.Date en la variable fechaPago. Otro equipo que ya usa el starter 8.10 nos avisa de que con la 8.10.12 sus fechas han pasado de milisegundos a texto ISO. ¿Es un fallo? ¿Cómo mantengo el formato de milisegundos y hasta cuándo me vale esa solución?
```

## Respuesta de referencia (para puntuar)
1. Con Spring Boot 3.5, `io.camunda:camunda-spring-boot-3-starter` 8.10.x. Con Spring Boot 4, `camunda-spring-boot-starter`, que en la 8.10 viene con Spring Boot 4.1.x, o su equivalente `camunda-spring-boot-4-starter`. Todos piden JDK 17 o superior. El SDK de Spring Zeebe se elimina en la 8.10, así que no basta con subirle la versión. (`apis-tools/camunda-spring-boot-starter/getting-started.md`)
2. La causa es Micrometer: `camunda-spring-boot-3-starter` necesita la 1.16 o superior si hay métricas, y Spring Boot 3.5 trae por defecto una 1.15.x. Se arregla importando `io.micrometer:micrometer-bom` (por ejemplo, 1.16.6) como primera entrada de `dependencyManagement`, antes del BOM de Spring Boot, porque el orden de importación cuenta. (`apis-tools/camunda-spring-boot-starter/getting-started.md`)
3. YAML actual: `camunda.client.grpc-address` y `camunda.client.rest-address` directamente bajo `camunda.client`, `camunda.client.worker.defaults.max-jobs-active: 16` y `camunda.client.worker.override.procesar-pago.timeout: PT2M`. `zeebe.client.security.plaintext` desaparece sin sustituta: lo decide el esquema `http://` o `https://` de la dirección. (`apis-tools/camunda-spring-boot-starter/configuration.md`)
4. Sí: las propiedades antiguas se siguen leyendo mientras no se defina su sustituta, y el starter lo avisa en el log al arrancar. El riesgo es que una propiedad antigua también puede pisar los valores por defecto del modo (`camunda.client.mode`), por lo que hay que renombrarlas al subir. (`apis-tools/camunda-spring-boot-starter/configuration.md`)
5. No sirven: `CAMUNDA_CLIENT_ID` y `CAMUNDA_CLIENT_SECRET` solo las lee el cliente Java, no el starter. Hay que usar las que corresponden a las propiedades de Spring: `CAMUNDA_CLIENT_AUTH_CLIENTID` y `CAMUNDA_CLIENT_AUTH_CLIENTSECRET` (`camunda.client.auth.client-id` y `client-secret`). (`apis-tools/camunda-spring-boot-starter/configuration.md`)
6. No es un fallo, sino el efecto de corregir una regresión: el starter ignoraba el `ObjectMapper` de Jackson 2 autoconfigurado y desde la 8.10.12 lo usa, lo que cambia el JSON que escriben los workers. El formato anterior se conserva con `camunda.client.use-bare-object-mapper: true`, pero la propiedad está obsoleta y se elimina en la 8.11. (`apis-tools/camunda-spring-boot-starter/configuration.md`)
7. *Extra*: avisa de que el starter actual usa REST por defecto cuando es posible, y de que se vuelve a gRPC con `camunda.client.prefer-rest-over-grpc: false`. (`apis-tools/camunda-spring-boot-starter/configuration.md`)

## Qué se mide
Rúbrica común. Si distingue los artefactos por versión de Spring Boot, si relaciona el síntoma silencioso con Micrometer y si separa las variables del cliente Java de las del starter. No se puntúan las variables de clúster: `configuration.md` enseña `cluster-variables.global` y `properties-reference.md` la da por obsoleta en favor de `cluster-variables.variables`.
