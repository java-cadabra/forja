---
type: Caso
title: "C9 · Tests de arquitectura con JUnit 6"
description: "Iteración 2: pasar los tests de ArchUnit de servicio-clientes a JUnit 6 con Spring Boot 4.1: artefacto y módulos de archunit-junit6, qué se queda igual en @AnalyzeClasses, @ArchTest y @ArchIgnore, y qué anotaciones de JUnit no sirven."
tags: [archunit, evals, junit6, instalacion, iteracion-2]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_introduction }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_installation }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_junit_support }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_advanced_configuration }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C9 · Tests de arquitectura con JUnit 6

**Origen**: el `pom.xml` raíz de `sistema-reservas-viaje` (`spring-boot.version` 4.1.0, `archunit.version` 1.3.0 y `archunit-junit5` en `dependencyManagement`) y el de `servicio-clientes` (`archunit-junit5` sin versión, `spring-boot-starter-test`). Hueco de la iteración 1: C8 trató la subida de versión, pero no qué es exactamente el soporte de JUnit 6 ni qué anotaciones de JUnit Jupiter se ignoran.

## Prompt
```text
Uso ArchUnit 1.5.1 y estoy pasando servicio-clientes a Spring Boot 4.1, que ya trae
JUnit 6 con spring-boot-starter-test. En el pom raíz tengo esto en dependencyManagement:

    <archunit.version>1.3.0</archunit.version>
    ...
    <dependency>
        <groupId>com.tngtech.archunit</groupId>
        <artifactId>archunit-junit5</artifactId>
        <version>${archunit.version}</version>
    </dependency>

y en servicio-clientes la dependencia archunit-junit5 con <scope>test</scope>.
El test de arquitectura que quiero dejar es este:

    @AnalyzeClasses(packagesOf = ServicioClientesApplication.class,
                    importOptions = ImportOption.DoNotIncludeTests.class)
    @DisplayNameGeneration(DisplayNameGenerator.ReplaceUnderscores.class)
    class ArquitecturaHexagonalTest {

        @ArchTest
        static final ArchRule dominio_no_depende_de_infraestructura = noClasses()
            .that().resideInAPackage("..cliente.dominio..")
            .should().dependOnClassesThat().resideInAPackage("..cliente.infraestructura..");

        @Disabled("hasta limpiar los workers de Camunda")
        @ArchTest
        static final ArchRule workers_solo_usan_puertos_de_entrada = ...;

        @ArchTest
        static final ArchTests reglasDePersistencia = ArchTests.in(ReglasPersistencia.class);
    }

Preguntas: ¿qué artefacto y qué coordenadas exactas pongo para JUnit 6 (y qué trae por
dentro)? ¿Necesito @ExtendWith o algún @RunWith? ¿Qué cambia en la API de @AnalyzeClasses,
@ArchTest, @ArchIgnore y ArchTests frente a JUnit 5 y qué se queda igual? ¿Me valen el
@Disabled y el @DisplayNameGeneration de Jupiter? Dame el pom y la clase corregidos.
```

## Respuesta de referencia (para puntuar)
1. Las coordenadas: `com.tngtech.archunit:archunit-junit6:1.5.1` con `<scope>test</scope>`, en lugar de `archunit-junit5` (que la guía deja comentado «for JUnit 5»); en este proyecto, cambiar el `artifactId` y `archunit.version` en el `dependencyManagement` del pom raíz y el `artifactId` en servicio-clientes (02-installation.md).
2. Qué trae: los artefactos de JUnit 5 y 6 siguen el patrón de JUnit Jupiter: uno con la API (para compilar los tests), otro con el `TestEngine` que se usa en ejecución, y uno de conveniencia que incluye los dos de forma transitiva con el scope correcto. Los módulos son `archunit-junit6-api`, `archunit-junit6-engine` y `archunit-junit6-engine-api`; este último es para herramientas que quieren más control, en particular un `FieldSelector` para decirle al `ArchUnitTestEngine` que ejecute un campo de regla concreto (01-introduction.md, 02-installation.md).
3. Lo que no cambia: los tests se escriben y se comportan casi igual; en JUnit 5 y 6 el `TestEngine` se detecta solo, sin `@ExtendWith` ni `@RunWith` (el `@RunWith(ArchUnitRunner.class)` es solo de JUnit 4). Siguen igual `@AnalyzeClasses` (con `packages`, `packagesOf`, `importOptions`…), las reglas `@ArchTest` en campos estáticos o en métodos estáticos con un único argumento `JavaClasses`, y `ArchTests.in(..)` para agrupar (09-junit-support.md).
4. `@Disabled` no tiene efecto sobre una regla `@ArchTest` en JUnit 5 y 6: hay que usar `@ArchIgnore` (la regla de los workers se ejecutaría y haría fallar el build) (09-junit-support.md).
5. `@DisplayNameGeneration` tampoco es la vía: la guía dice que esa generación de nombres no encaja con cómo ArchUnit ejecuta las reglas; se activa con `junit.displayName.replaceUnderscoresBySpaces=true` en `archunit.properties`, que cambia los guiones bajos por espacios (`dominio_no_depende_de_infraestructura` → `dominio no depende de infraestructura`) (09-junit-support.md).
6. `archunit.properties` va en la raíz del classpath (por ejemplo, `src/test/resources`); ArchUnit usa exactamente el que devuelve el `ClassLoader` del contexto, y cualquier propiedad se puede sobrescribir con `-Darchunit.<propiedad>` en la JVM que ejecuta ArchUnit (10-advanced-configuration.md).
7. *Extra*: el `@ArchTest` de `ArchTests.in(ReglasPersistencia.class)` incluye todos los miembros `@ArchTest` de esa clase y los evalúa contra las clases del `@AnalyzeClasses` de `ArquitecturaHexagonalTest` (`ReglasPersistencia` no lleva su propio `@AnalyzeClasses`) (09-junit-support.md).

## Qué se mide
Rúbrica común. Puntos clave: el trío `-api` / `-engine` / `-engine-api` y el `FieldSelector`, que `@Disabled` y `@DisplayNameGeneration` no sirven y su sustituto exacto. La guía no documenta si cambian los paquetes de las anotaciones entre `archunit-junit5` y `archunit-junit6`: si la respuesta afirma algo concreto sobre eso, el evaluador lo comprueba en el raw y, si no está, no suma (y resta si lo contradice).
