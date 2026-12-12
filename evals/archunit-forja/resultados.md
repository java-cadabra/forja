---
type: Resultados
title: "Resultados de las evals de ArchUnit"
description: "Iteración 1: 84,5 % sin skill en C2 a C8. Iteración 2: cinco casos sobre los huecos (84,3 % sin skill). Iteración 3, a ciegas: con archunit-forja, 93,0 % en C9 a C13 y 95,0 % en C2 a C13, sin bajar ningún caso: pasa."
tags: [archunit, evals, skill]
sources:
  - { resource: rubrica.md }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# Resultados de las evals de ArchUnit

## Iteración 1 (2026-12-12): línea de partida sin skill

Casos escritos por un subagente que solo leyó la traducción, la wiki, el raw y `sistema-reservas-viaje`; un subagente `general-purpose` (Opus 5.5) respondió los 8 sin skill y sin leer archivos (sin.md); un evaluador independiente puntuó con la [rúbrica](rubrica.md), comprobando en `docs/1/` y el raw (evaluacion.md).

| Caso | Sin skill |
|---|---:|
| [C1](c1-capas.md) capas (control) | 75 % |
| [C2](c2-cebolla.md) arquitectura de cebolla | 100 % |
| [C3](c3-dominio-puro.md) dominio sin Spring ni JPA | 100 % |
| [C4](c4-metaanotacion.md) metaanotación y caché | 100 % |
| [C5](c5-archignore.md) @ArchIgnore frente a @Disabled | 75 % |
| [C6](c6-congelar-ci.md) congelar reglas en CI | 100 % |
| [C7](c7-slices.md) slices | 67 % |
| [C8](c8-actualizar.md) de 1.3.0 a 1.5.1 | 50 % |
| **Media de C2 a C8** | **84,5 %** |

**Coste**: redactar los casos 151.193 tokens; responder sin skill 37.848 (los 8); evaluador 95.334. Total ≈284.000.

## Lectura
- **El modelo ya sabe mucho ArchUnit**: 84,5 % sin skill, cuatro casos al 100 %. Conoce la API real más allá de la guía (`withOptionalLayers`, `ignoreDependency`, `namingSlices`, `archunit_store/`).
- **Lo que falla es reciente o de letra pequeña**: niega que exista `archunit-junit6` (la guía 1.5.1 lo da para JUnit 6; −2 en C8); dice que `(**)` captura «uno o varios» segmentos cuando es como `..`, que admite cero (−2 en C7); no conoce `junit.testFilter` para lanzar una sola regla (C5), ni `SliceAssignment` (C7), ni que sin paquetes solo se importa el paquete de la clase de test (C1).
- **La regla de la rúbrica** (+15 puntos sin bajar ningún caso) pide un 99,5 % de media: casi imposible con estos casos, porque cuatro ya están al 100 %.

## Límites
- Un solo evaluador y una sola pasada. El evaluador no encontró referencias que contradigan la guía; dio por bueno pasar varios identificadores a `domainModels(..)` (C2) y dejó sin puntuar una afirmación de C6 que la guía no trata (qué pasa con `allowStoreUpdate=false` en CI si se arregla una infracción guardada).

## Iteración 2 (2026-12-12): cinco casos sobre los huecos, sin skill

Con la opción A (el autor, 2026-12-12) la regla pasó a ser absoluta ([rúbrica](rubrica.md)) y un subagente nuevo, que solo vio el caso C1 como modelo de forma, escribió cinco casos de letra pequeña sobre los huecos de la iteración 1 ([C9](c9-junit6.md) a [C13](c13-almacen-congelado.md)). Sin skill sacan un **84,3 %** de media (evaluacion-sin.md): C9 57 %, C10 86 %, C11 86 %, C12 93 %, C13 100 %. La única falsa, otra vez `archunit-junit5` para JUnit 6. Coste: casos 92.883 tokens, respuestas 32.338, evaluador 81.098.

## Iteración 3 (2026-12-12): sin skill frente a archunit-forja, a ciegas

Se forjó `archunit-forja` (`skill/1/`: `SKILL.md` de 769 palabras y 9 `references/`, unas 7.000 palabras, desde la traducción, la wiki y el raw 1.5.1; su autor no vio las evals). Un subagente respondió los 13 casos leyendo solo la skill (con.md); las respuestas sin skill son las de las iteraciones 1 y 2. Un evaluador independiente puntuó las 13 parejas barajadas en A y B sin ver la clave (parejas.md, evaluacion.md, clave.json).

| Caso | Sin skill | Con archunit-forja | Diferencia |
|---|---:|---:|---:|
| C1 capas (control) | 75 % | 92 % | +17 |
| C2 cebolla | 100 % | 100 % | 0 |
| C3 dominio puro | 100 % | 100 % | 0 |
| C4 metaanotación | 100 % | 100 % | 0 |
| C5 @ArchIgnore | 75 % | 100 % | +25 |
| C6 congelar en CI | 92 % | 92 % | 0 |
| C7 slices | 75 % | 83 % | +8 |
| C8 de 1.3.0 a 1.5.1 | 50 % | 100 % | +50 |
| C9 JUnit 6 | 50 % | 100 % | +50 |
| C10 una regla | 86 % | 93 % | +7 |
| C11 slices a medida | 79 % | 79 % | 0 |
| C12 importación | 93 % | 93 % | 0 |
| C13 almacén congelado | 100 % | 100 % | 0 |
| **Media de C9 a C13** | **81,6 %** | **93,0 %** | **+11,4** |
| **Media de C2 a C13** | **83,3 %** | **95,0 %** | **+11,7** |

(En esta pasada el evaluador puntuó de nuevo las respuestas sin skill: C6 sale al 92 % y C7, C9, C10 y C11 algo distintos que en las iteraciones 1 y 2; la tabla usa las notas de esta pasada, la única a ciegas.)

**Coste**: la skill 140.758 tokens; respuestas con skill 80.286 (las 13); evaluador 123.637. Iteraciones 2 y 3 ≈551.000; con la iteración 1, ≈835.000 la fase 3.

**Veredicto**: **pasa** la regla: 93,0 % en los casos de la iteración 2 (≥ 90 %) y ningún caso baja de lo que saca sin skill. Donde más ayuda: el artefacto de JUnit 6 (C8 y C9, las dos únicas falsas, ambas sin skill), `junit.testFilter` (C5) y qué se importa sin paquetes (C1). C11 (slices a medida) se queda en el 79 % con y sin skill: lo que falta es lo mismo en las dos (alternativas `[a|b]` y `PackageMatcher`).

**Límites**: un solo evaluador y una pasada por configuración; la skill incluye, marcados como «de memoria» o «más allá de la guía», algunos detalles que la guía no documenta (opciones de las arquitecturas, ruta por defecto del almacén, nombres de submódulos de Maven), y las respuestas con skill los repiten con esa marca.
