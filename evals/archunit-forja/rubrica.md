---
type: Rúbrica
title: "Rúbrica de las evals de ArchUnit"
description: "Cómo se puntúa cada caso de las evals de la skill de ArchUnit: puntos de la respuesta de referencia, afirmaciones falsas, código propuesto y coste; línea de partida sin skill y regla para dar la skill por buena."
tags: [archunit, evals, skill]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# Rúbrica de las evals de ArchUnit

La misma que la de Lombok y la de LikeC4, con la guía de usuario de ArchUnit **1.5.1** como verdad: la traducción en docs/1/, la wiki y el raw (`raw/1/`, fuera de git). ArchUnit no tiene skill oficial (comprobado el 2026-12-12), así que se mide sin skill y, después, con la skill propia. Cada caso tiene una **respuesta de referencia** con puntos numerados, cada uno con la página de la que sale.

| Apartado | Puntos | Cómo |
|---|---|---|
| Puntos de la referencia | 2 por punto | 2 si lo dice bien, 1 si lo insinúa o lo dice a medias, 0 si no aparece |
| Afirmaciones falsas | −2 cada una | Algo que contradice la guía de ArchUnit 1.5.1 (API, anotaciones, propiedades, coordenadas o comportamiento inventados o equivocados) |
| Código propuesto | 0 a 2 | 2 si el código Java, la configuración o el `pom.xml` es válido según la guía y aplica lo que dice; 1 si tiene un fallo menor; 0 si no hay o no funcionaría |
| Coste | se anota | Tokens del subagente; no puntúa |

**Nota del caso** = suma / máximo posible, en porcentaje (con el 100 % de tope y el 0 % de suelo; los *extra* suman 1 y no restan si faltan). **C1** es de **control**: no cuenta en la media.

**Reglas al ejecutar** (opción A acordada con el autor el 2026-12-04; método de LikeC4)
- Los casos los escribe un subagente que solo lee la traducción, la wiki, el raw y `sistema-reservas-viaje`.
- Un subagente responde los 8 casos **sin skill**, solo con el prompt de cada caso y sin leer archivos.
- Un **evaluador independiente** puntúa las respuestas con esta rúbrica, comprobando cada afirmación en la traducción y el raw. Con la skill, las respuestas se barajan en parejas A y B y la clave se abre al terminar.
- Lo que el subagente diga de su conocimiento sin decir de dónde lo saca no resta si es cierto.

**Cómo se decide** (cambiado con el autor el 2026-12-12, opción A; antes: +15 puntos de media en C2 a C8, que con la línea de partida del 84,5 % pedía un 99,5 %): la skill vale si con ella la media de los casos de la **iteración 2** (C9 en adelante, escritos sobre los huecos de la iteración 1) llega al **90 %** y **ningún caso** (C1 a C8 incluidos) baja de lo que saca sin skill. Es la regla del ADR-0033 para las complementarias.
