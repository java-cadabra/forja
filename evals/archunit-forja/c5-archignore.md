---
type: Caso
title: "C5 · @ArchIgnore frente a @Disabled"
description: "Por qué @Disabled no apaga una regla @ArchTest en JUnit 5 ni en JUnit 6, cómo se ignora con @ArchIgnore, cómo se ejecuta una sola regla y los nombres visibles sin @DisplayNameGeneration."
tags: [archunit, evals, junit, ignorar]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_junit_support }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_installation }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_lang_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_library_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_advanced_configuration }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C5 · @ArchIgnore frente a @Disabled

**Origen**: el `pom.xml` de `servicio-clientes` (`archunit-junit5`, Spring Boot 4.1) y una regla real que falla: la de dominio sin Spring, por `Cliente extends AbstractAggregateRoot`.

## Prompt
```text
Uso ArchUnit 1.5.1 con JUnit 5 en servicio-clientes, y vamos a pasar a JUnit 6. Mientras
arreglo una infracción he desactivado una regla así:

@AnalyzeClasses(packagesOf = ServicioClientesApplication.class)
class ArquitecturaTest {

    @Disabled("Cliente extiende AbstractAggregateRoot, pendiente")
    @ArchTest
    static final ArchRule dominio_no_depende_de_spring = noClasses()
        .that().resideInAPackage("..cliente.dominio..")
        .should().dependOnClassesThat().resideInAPackage("org.springframework..");
}

y el build sigue en rojo por esa regla. Además:
- En local quiero lanzar solo esa regla, sin las demás.
- Puse @DisplayNameGeneration(DisplayNameGenerator.ReplaceUnderscores.class) en la clase
  para que el informe diga "dominio no depende de spring" y no cambia nada.
¿Qué pasa y cómo lo hago bien? ¿Cambia algo de esto con JUnit 6?
```

## Respuesta de referencia (para puntuar)
1. En JUnit 5 y 6 `@Disabled` no tiene efecto sobre las reglas de ArchUnit: hay que anotar el campo (o el método) `@ArchTest` con `@ArchIgnore`. Con JUnit 6 es igual (09-junit-support.md).
2. Los tests se escriben igual en JUnit 5 y 6 (el `TestEngine` se detecta solo; `@RunWith(ArchUnitRunner.class)` es solo de JUnit 4); lo que cambia al pasar a JUnit 6 es el artefacto: `archunit-junit6` en lugar de `archunit-junit5` (02-installation.md, 09-junit-support.md).
3. Para ejecutar una sola regla: `junit.testFilter=dominio_no_depende_de_spring` en `archunit.properties` (en la raíz del classpath, p. ej. `src/test/resources`; varios nombres separados por comas) o, sin tocar el archivo, `-Darchunit.junit.testFilter=dominio_no_depende_de_spring` (09-junit-support.md, 10-advanced-configuration.md).
4. Los nombres visibles no salen de `@DisplayNameGeneration` (no encaja con cómo ArchUnit ejecuta las reglas): se activan con `junit.displayName.replaceUnderscoresBySpaces=true` en `archunit.properties`, que cambia los guiones bajos por espacios (09-junit-support.md).
5. Mejor que ignorar la regla entera: dejarla activa y ignorar solo la infracción conocida con `archunit_ignore_patterns.txt`, o congelarla con `FreezingArchRule`, para que no entren infracciones nuevas mientras tanto (07-the-lang-api.md, 08-the-library-api.md).

## Qué se mide
Rúbrica común. Puntos clave: `@Disabled` sin efecto también en JUnit 6, `junit.testFilter` por nombre de campo y la propiedad de los nombres visibles en lugar de la anotación de JUnit.
