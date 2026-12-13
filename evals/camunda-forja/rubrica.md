---
type: Rúbrica
title: "Rúbrica de las evals de Camunda"
description: "Cómo se puntúa cada caso de las evals de Camunda 8.10 (skills oficiales frente a sin skill) y cómo se decide con el resultado."
tags: [camunda, evals, skill]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# Rúbrica de las evals de Camunda

La misma que la de LikeC4, con la documentación de Camunda **8.10** como verdad: la traducción en docs/8/ y el raw (`raw/8/`, fuera de git). Cada caso tiene una respuesta de referencia con puntos numerados, cada uno con su página.

| Apartado | Puntos | Cómo |
|---|---|---|
| Puntos de la referencia | 2 por punto | 2 bien, 1 a medias, 0 si no aparece |
| Afirmaciones falsas | −2 cada una | contradice la documentación |
| Código propuesto | 0 a 2 | 2 válido, 1 con un fallo menor, 0 no funcionaría |
| Coste | se anota | `consumo.py --subagentes` |

**Nota del caso** = suma / máximo posible, en porcentaje (tope, el 100 %; los *extra* suman 1 y no restan si faltan). **C1** es de control y no cuenta en la media.

**Lo que la traducción no cubre** (FEEL, elementos BPMN, API REST) no suma ni resta, salvo que el evaluador encuentre en el raw una frase que lo contradiga. Los fallos conocidos del original, anotados en el registro, no se usan como referencia.

**Cómo se decide** (ADR-0033)
- Media de C2 a C9 de al menos el **90 %** con las oficiales y ningún caso por debajo de lo que saca sin skill: se adoptan tal cual.
- Si ayudan pero algún caso queda por debajo del **80 %**: ese tema es candidato a la capa propia.
- Si no mejoran la media o empeoran algún caso: se debate con el autor una skill propia.
