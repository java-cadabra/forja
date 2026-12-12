---
type: Caso
title: "C1 · Regla de capas del servicio de clientes"
description: "Caso de control: un primer test con @AnalyzeClasses y @ArchTest y una regla layeredArchitecture() con las tres capas de servicio-clientes."
tags: [archunit, evals, junit, capas, control]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_getting_started }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_what_to_check }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_core_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_lang_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_junit_support }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C1 · Regla de capas del servicio de clientes

**Origen**: `docs/doc_arquitectura.md` de `sistema-reservas-viaje` (sección «Arquitectura Hexagonal», «Estructura de Capas») y los paquetes reales de `servicio-clientes` (`dev.javacadabra.reservasviaje.cliente.{dominio,aplicacion,infraestructura}`; el test irá en `src/test/java/.../cliente/arquitectura`, que hoy está vacío). Caso de control, fácil: un modelo sin skill debería sacarlo casi entero.

## Prompt
```text
Uso ArchUnit 1.5.1 con JUnit 5 (archunit-junit5 ya está en el pom de servicio-clientes).
Quiero un primer test de arquitectura para servicio-clientes, que sigue arquitectura
hexagonal con tres capas bajo dev.javacadabra.reservasviaje.cliente:

- dominio: modelo/agregado/Cliente, modelo/entidad/TarjetaCredito, modelo/objetovalor,
  repositorio/ClienteRepositorio, evento, excepcion
- aplicacion: puerto/entrada/*UseCase, servicio/ClienteServicio, dto, mapper
- infraestructura: adaptador/entrada/camunda/*Worker, adaptador/entrada/rest,
  adaptador/salida/persistencia, configuracion

La regla: nadie accede a infraestructura; a aplicacion solo accede infraestructura; a
dominio solo acceden aplicacion e infraestructura. La aplicación arranca con
ServicioClientesApplication, en el paquete raíz cliente.

Escríbeme la clase de test (la quiero en
src/test/java/dev/javacadabra/reservasviaje/cliente/arquitectura) con layeredArchitecture()
y explícame cómo la ejecuta JUnit y qué clases importa exactamente.
```

## Respuesta de referencia (para puntuar)
1. Una clase con `@AnalyzeClasses(..)` y la regla como campo `@ArchTest static final ArchRule`: en JUnit 5 y 6 el `TestEngine` de ArchUnit se detecta solo (el `@RunWith(ArchUnitRunner.class)` es solo de JUnit 4), y el soporte importa (o reutiliza de la caché) las clases y evalúa la regla sin llamar a `check(..)` (03-getting-started.md, 09-junit-support.md).
2. Qué se importa: `packages = "dev.javacadabra.reservasviaje.cliente"` o, mejor para las refactorizaciones, `packagesOf = ServicioClientesApplication.class`. Sin paquetes ni ubicaciones se importaría solo el paquete de la clase de test, `cliente.arquitectura`, y la regla no vería el código de producción (09-junit-support.md).
3. Dejar fuera las clases de test con `importOptions = DoNotIncludeTests.class` (y `DoNotIncludeJars.class`): al importar `cliente` entrarían también los tests de `cliente.infraestructura.rest`, `cliente.dominio.modelo`… y caerían dentro de las capas (09-junit-support.md, 06-the-core-api.md).
4. La regla con la forma de la guía: `layeredArchitecture().consideringAllDependencies().layer("Dominio").definedBy("..cliente.dominio..")` (y lo mismo con aplicación e infraestructura), `.whereLayer("Infraestructura").mayNotBeAccessedByAnyLayer()`, `.whereLayer("Aplicacion").mayOnlyBeAccessedByLayers("Infraestructura")` y `.whereLayer("Dominio").mayOnlyBeAccessedByLayers("Aplicacion", "Infraestructura")` (04-what-to-check.md).
5. Los identificadores de paquete: `..` es cualquier número de segmentos, incluido cero, así que `..cliente.dominio..` abarca `dominio` y todos sus subpaquetes; el patrón se compara con el nombre del paquete de la clase, no con su nombre completo (06-the-core-api.md).
6. *Extra*: si falla, lanza un `AssertionError` con el texto completo de la regla y todas las infracciones, con la clase y el número de línea (07-the-lang-api.md).

## Qué se mide
Rúbrica común. Caso de control: si la skill no mejora aquí, el resto de casos decide. Puntos clave: que la clase de test en `cliente.arquitectura` no basta para importar sin indicar paquetes, y que hay que dejar fuera los tests.
