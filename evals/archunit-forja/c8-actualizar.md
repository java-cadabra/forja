---
type: Caso
title: "C8 · Pasar de ArchUnit 1.3.0 a 1.5.1 con JUnit 6"
description: "Actualizar sistema-reservas-viaje de ArchUnit 1.3.0 a 1.5.1 con Spring Boot 4.1 y JUnit 6: archunit-junit6 frente a archunit-junit5, los módulos api y engine, qué no cambia en los tests, el should vacío y lo que la guía no cuenta."
tags: [archunit, evals, instalacion, junit, actualizar]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_introduction }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_installation }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_junit_support }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_advanced_configuration }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C8 · Pasar de ArchUnit 1.3.0 a 1.5.1 con JUnit 6

**Origen**: el `pom.xml` raíz de `sistema-reservas-viaje` (`archunit.version` 1.3.0, `archunit-junit5` en `dependencyManagement`, Spring Boot 4.1.0, Java 25) y los poms de los seis servicios con `archunit-junit5` en `test`; en `servicio-clientes` el paquete `dominio/servicio` está vacío.

## Prompt
```text
Uso ArchUnit 1.3.0 y quiero pasar a 1.5.1. El proyecto es un multimódulo Maven con Spring
Boot 4.1 (los tests ya corren en JUnit 6). El pom raíz tiene:

<properties>
    <java.version>25</java.version>
    <archunit.version>1.3.0</archunit.version>
</properties>
<dependencyManagement>
    <dependencies>
        <dependency>
            <groupId>com.tngtech.archunit</groupId>
            <artifactId>archunit-junit5</artifactId>
            <version>${archunit.version}</version>
        </dependency>
    </dependencies>
</dependencyManagement>

y cada uno de los seis servicios declara archunit-junit5 con <scope>test</scope>.

1. ¿Basta con subir la versión o cambio de artefacto? ¿Tengo que añadir aparte el engine?
2. ¿Tengo que tocar los tests (@AnalyzeClasses, @ArchTest, @ArchIgnore)?
3. Tenemos una regla común sobre "..dominio.servicio.." y en servicio-clientes ese paquete
   está vacío: la regla falla diciendo que no hay clases. ¿Es algo nuevo de 1.5? ¿Lo
   desactivo en archunit.properties?
4. ¿Qué más ha cambiado entre 1.3.0 y 1.5.1 que deba revisar?
```

## Respuesta de referencia (para puntuar)
1. Con JUnit 6 el artefacto es `com.tngtech.archunit:archunit-junit6:1.5.1` en `test`; `archunit-junit5` queda para JUnit 5. Hay que cambiar el `artifactId` en el `dependencyManagement` del pom raíz y en los seis servicios, además de la versión (02-installation.md).
2. No hace falta añadir el engine: `archunit-junit6` es el artefacto de conveniencia que trae de forma transitiva la API (`archunit-junit6-api`) y el motor (`archunit-junit6-engine`) con el ámbito correcto, como JUnit Jupiter; `archunit-junit6-engine-api` es para herramientas que quieren controlar la ejecución (01-introduction.md, 02-installation.md).
3. Los tests no cambian: en JUnit 5 y 6 se escriben igual, con `@AnalyzeClasses` y `@ArchTest`, el `TestEngine` se detecta solo y `@Disabled` sigue sin efecto (`@ArchIgnore`) (09-junit-support.md).
4. Por defecto ArchUnit hace fallar una regla cuyo `should` se evalúa sobre un conjunto vacío, para no tener reglas que no comprueban nada (p. ej., tras renombrar un paquete). Para el paquete vacío de clientes, `allowEmptyShould(true)` en esa regla; `archRule.failOnEmptyShould=false` en `archunit.properties` lo permite en **todas** las reglas y no conviene (10-advanced-configuration.md).
5. La guía de usuario no trae notas de versión ni guía de migración: si ese comportamiento es nuevo y qué más cambia entre 1.3.0 y 1.5.1 hay que mirarlo en las notas de versión de ArchUnit (GitHub), no darlo por la guía; una respuesta que remite ahí y no inventa cambios concretos se lleva el punto (toda la guía, 01-introduction.md a 10-advanced-configuration.md).
6. *Extra*: `archunit.properties` solo se lee de la raíz del classpath (`src/test/resources`), y cualquier propiedad se puede sobrescribir con `-Darchunit.<propiedad>` (10-advanced-configuration.md).

## Qué se mide
Rúbrica común. Puntos clave: `archunit-junit6` para JUnit 6 sin añadir el engine, `allowEmptyShould` por regla en vez de la propiedad global, y no inventar cambios de versión que la guía no cuenta (un cambio concreto falso resta como afirmación falsa; uno cierto dicho por conocimiento propio no resta).
