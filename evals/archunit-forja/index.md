---
type: Índice
title: "Evals de ArchUnit"
description: "Casos para medir una futura skill de ArchUnit 1.5.1 frente a no llevar skill, con el sistema de reservas de viaje del autor."
tags: [archunit, evals, skill]
sources:
  - { resource: rubrica.md }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# Evals de ArchUnit

- [Rúbrica](rubrica.md)
- [Resultados](resultados.md) (iteración 1: 84,5 % sin skill; iteración 3, a ciegas: con `archunit-forja`, 93,0 % en C9 a C13 y 95,0 % en C2 a C13, sin bajar ningún caso)

## Casos

| Caso | Tema | Páginas |
|---|---|---|
| [C1](c1-capas.md) | Control: regla de capas de servicio-clientes con layeredArchitecture() | 03-getting-started, 04-what-to-check, 06-the-core-api, 07-the-lang-api, 09-junit-support |
| [C2](c2-cebolla.md) | onionArchitecture() con modelo, servicios del dominio, aplicación y adaptadores | 08-the-library-api, 06-the-core-api, 07-the-lang-api |
| [C3](c3-dominio-puro.md) | El dominio sin Spring ni JPA, con because() y as() | 06-the-core-api, 07-the-lang-api, 08-the-library-api |
| [C4](c4-metaanotacion.md) | Una metaanotación @AnalyzeClasses para los seis servicios, sin tests ni JAR, y la caché | 09-junit-support, 06-the-core-api |
| [C5](c5-archignore.md) | @ArchIgnore frente a @Disabled en JUnit 5 y 6 | 09-junit-support, 02-installation, 07-the-lang-api, 08-the-library-api, 10-advanced-configuration |
| [C6](c6-congelar-ci.md) | FreezingArchRule en integración continua | 08-the-library-api, 10-advanced-configuration |
| [C7](c7-slices.md) | Slices de servicio-clientes: (*) frente a (**), ciclos y adaptadores independientes | 08-the-library-api, 06-the-core-api, 04-what-to-check |
| [C8](c8-actualizar.md) | Pasar de 1.3.0 a 1.5.1 con JUnit 6 | 01-introduction, 02-installation, 09-junit-support, 10-advanced-configuration |
| [C9](c9-junit6.md) | Iteración 2: JUnit 6 con Spring Boot 4.1: archunit-junit6 y sus módulos, qué no cambia en la API, @Disabled y @DisplayNameGeneration | 01-introduction, 02-installation, 09-junit-support, 10-advanced-configuration |
| [C10](c10-una-regla.md) | Iteración 2: lanzar una regla o varias con junit.testFilter desde Maven o el IDE; nombre del campo frente al visible | 01-introduction, 09-junit-support, 10-advanced-configuration |
| [C11](c11-slices-a-medida.md) | Iteración 2: SliceAssignment propio y la semántica de (*), (**), * y .. con el paquete raíz | 06-the-core-api, 08-the-library-api |
| [C12](c12-importacion.md) | Iteración 2: qué importa @AnalyzeClasses, ImportOption propias, clases que faltan, stubs y classResolver | 06-the-core-api, 09-junit-support, 10-advanced-configuration |
| [C13](c13-almacen-congelado.md) | Iteración 2: FreezingArchRule a fondo: almacén, allowStoreCreation/allowStoreUpdate, refreeze, comparador de líneas y CI | 07-the-lang-api, 08-the-library-api, 10-advanced-configuration |
