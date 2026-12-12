---
type: Caso
title: "C10 · Lanzar solo una regla o un subconjunto"
description: "Iteración 2: ejecutar una o varias reglas @ArchTest de servicio-clientes desde Maven o el IDE con junit.testFilter, su paso como propiedad del sistema, el nombre que hay que usar frente al nombre visible y el FieldSelector del engine."
tags: [archunit, evals, junit, filtro, iteracion-2]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_introduction }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_junit_support }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_advanced_configuration }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C10 · Lanzar solo una regla o un subconjunto

**Origen**: la configuración de `maven-surefire-plugin` 3.5.2 del pom de `servicio-clientes` (excluye `**/*IT.java` y `**/*IntegrationTest.java`) y una clase de reglas de `servicio-clientes` con nombres en snake_case. Hueco de la iteración 1: nadie preguntó cómo filtrar reglas sueltas ni qué nombre usa el filtro.

## Prompt
```text
Uso ArchUnit 1.5.1 con JUnit 6 en servicio-clientes. Tengo esta clase (y en
src/test/resources/archunit.properties la línea
junit.displayName.replaceUnderscoresBySpaces=true):

    @AnalyzeClasses(packagesOf = ServicioClientesApplication.class,
                    importOptions = ImportOption.DoNotIncludeTests.class)
    class ArquitecturaHexagonalTest {
        @ArchTest static final ArchRule dominio_no_depende_de_spring = ...;
        @ArchTest static final ArchRule dominio_no_depende_de_infraestructura = ...;
        @ArchTest static final ArchRule workers_solo_usan_puertos_de_entrada = ...;
        @ArchTest static final ArchRule sin_ciclos_entre_adaptadores = ...;
        @ArchTest static void mappers_sin_estado(JavaClasses clases) { ... }
    }

Mientras arreglo los workers de Camunda quiero lanzar solo
workers_solo_usan_puertos_de_entrada, y a veces esa más mappers_sin_estado, sin tocar el
código. He probado:

    mvn -pl servicio-clientes test -Dtest='ArquitecturaHexagonalTest#workers solo usan puertos de entrada'

y se ejecutan todas o ninguna. ¿Cómo filtro una regla o varias desde Maven y desde
IntelliJ? ¿Qué nombre tengo que usar, el del campo o el que sale en el informe? ¿Sirve para
el método mappers_sin_estado? ¿Dónde pongo la propiedad para que la vea ArchUnit cuando
Surefire lanza los tests en otra JVM? Y si quiero que las demás no se ejecuten nunca
mientras tanto, ¿les pongo @Disabled?
```

## Respuesta de referencia (para puntuar)
1. El filtro de ArchUnit es la propiedad `junit.testFilter` de `archunit.properties`, con el **nombre del campo o del método**; varios nombres se separan con `,`: `junit.testFilter=workers_solo_usan_puertos_de_entrada,mappers_sin_estado` (vale también para el método `@ArchTest` estático) (09-junit-support.md).
2. Como toda propiedad de `archunit.properties`, se puede pasar al vuelo como propiedad del sistema con el prefijo `archunit.`: `-Darchunit.junit.testFilter=workers_solo_usan_puertos_de_entrada` (09-junit-support.md, 10-advanced-configuration.md).
3. Esa propiedad del sistema tiene que llegar a la JVM que ejecuta ArchUnit (la guía: «passing a system property to the respective JVM process executing ArchUnit»); con Surefire en una JVM aparte, en la configuración del IDE o del plugin que lanza los tests, no solo en la línea de `mvn` (10-advanced-configuration.md).
4. El nombre del filtro es el del campo o método, no el visible: `junit.displayName.replaceUnderscoresBySpaces=true` solo cambia cómo aparece en el informe (`workers solo usan puertos de entrada`); si se omite o es `false`, se usan los nombres originales (09-junit-support.md).
5. `archunit.properties` se lee exactamente del que devuelve el `ClassLoader` del contexto en la raíz del classpath (`src/test/resources`); si se deja `junit.testFilter` escrito ahí, filtra en todas las ejecuciones, CI incluida, así que para algo puntual es mejor la propiedad del sistema (10-advanced-configuration.md).
6. Para herramientas (como un IDE) el módulo `archunit-junit6-engine-api` trae un `FieldSelector` con el que se le indica al `ArchUnitTestEngine` que ejecute un campo de regla concreto (01-introduction.md).
7. *Extra*: para que las otras no se ejecuten, `@Disabled` no tiene efecto en JUnit 5 y 6; es `@ArchIgnore` (09-junit-support.md).

## Qué se mide
Rúbrica común. Puntos clave: que el filtro usa el nombre del campo o método y no el visible, la coma para varios, y que la propiedad tiene que llegar a la JVM que ejecuta ArchUnit. La guía no documenta si `-Dtest=Clase#metodo` de Surefire selecciona reglas `@ArchTest`: afirmarlo sin fuente no suma.
