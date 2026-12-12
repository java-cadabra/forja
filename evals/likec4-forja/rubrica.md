---
type: Rúbrica
title: "Rúbrica de las evals de LikeC4"
description: "Cómo se puntúa cada caso de las evals de LikeC4 (skill oficial likec4-dsl frente a sin skill): puntos de la respuesta de referencia, afirmaciones falsas, código propuesto y coste; y cuándo se adopta la oficial."
tags: [likec4, evals, skill]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# Rúbrica de las evals de LikeC4

La misma que la de lombok-1, con la documentación de LikeC4 **1.61.1** como verdad: la traducción en docs/1/ y el raw (`raw/1/`, fuera de git). Cada caso tiene una **respuesta de referencia** con puntos numerados, cada uno con la página de la que sale.

| Apartado | Puntos | Cómo |
|---|---|---|
| Puntos de la referencia | 2 por punto | 2 si lo dice bien, 1 si lo insinúa o lo dice a medias, 0 si no aparece |
| Afirmaciones falsas | −2 cada una | Algo que contradice la documentación de LikeC4 1.61.1 (sintaxis, opciones de la CLI, API o comportamiento inventados o equivocados) |
| Código propuesto | 0 a 2 | 2 si el DSL, la orden o el código es válido según la documentación y aplica lo que dice; 1 si tiene un fallo menor; 0 si no hay o no funcionaría |
| Coste | se anota | Tokens del subagente (`consumo.py --subagentes`); no puntúa |

**Nota del caso** = suma / máximo posible, en porcentaje (con el 100 % de tope; los *extra* suman 1 y no restan si faltan). **C1** es de **control**: no cuenta en la media.

**Reglas al ejecutar** (decisión C del autor, 2026-12-11)
- Los casos los escribe un subagente que solo lee la traducción, el raw y `sistema-reservas-viaje`, **sin ver la skill oficial**.
- Un subagente responde todos los casos **sin skill** (sin leer archivos) y otro **con la skill oficial** `likec4-dsl` de la etiqueta `v1.61.1` (sin su carpeta `evals/`; solo puede leer la skill).
- Un **evaluador independiente** puntúa cada pareja de respuestas barajada en A y B, sin saber cuál lleva skill, comprobando las afirmaciones en la traducción y el raw. La clave se abre al terminar.

**Cómo se decide**
- **Se adopta la oficial** (va al catálogo de meta-harness como skill de terceros, con su licencia MIT) si con ella la media de C2 a C8 llega al **90 %** y ningún caso baja de lo que saca sin skill.
- Si con ella algún caso se queda por debajo del **80 %**, ese tema es el candidato a una **skill complementaria** propia (y a su parte de la fase 2).
