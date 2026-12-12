---
type: Rúbrica
title: "Rúbrica de las evals de lombok-1"
description: "Cómo se puntúa cada caso de las evals de la skill lombok-1: puntos de la respuesta de referencia, afirmaciones falsas, código propuesto y coste."
tags: [lombok, evals, skill]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# Rúbrica de las evals de lombok-1

Cada caso tiene una **respuesta de referencia** con puntos numerados, sacados de la wiki (cada uno con su nota). Se puntúa igual sin skill y con skill.

| Apartado | Puntos | Cómo |
|---|---|---|
| Puntos de la referencia | 2 por punto | 2 si lo dice bien, 1 si lo insinúa o lo dice a medias, 0 si no aparece |
| Afirmaciones falsas | −2 cada una | Algo que contradice la documentación de lombok 1.18.48 (la wiki o `docs/1/`) |
| Código propuesto | 0 a 2 | 2 si compila (a juicio del evaluador) y aplica lo que dice; 0 si no hay código o es incorrecto |
| Coste | se anota | Tokens del subagente (`consumo.py --subagentes`); no puntúa, se compara |

**Nota del caso** = suma / máximo posible, en porcentaje. **Nota de la eval** = media de los casos que miden (C3 a C8). C1 y C2 son **casos de control**: sacan el 100 % sin skill, no cuentan en la media y solo sirven para comprobar que la skill no empeora lo que el modelo ya hace bien.

**Reglas al ejecutar**
- Un subagente por caso y configuración, con **solo el prompt del caso** (que ya lleva el código). Sin skill: se le prohíbe leer archivos, para que no use la wiki ni la traducción.
- Lo que el subagente diga de su conocimiento sin decir de dónde lo saca **no** resta si es cierto.
- Los puntos que la referencia marca como *extra* no restan si faltan; suman 1 si aparecen.
- La skill vale si sube la nota media de C3 a C8 al menos 15 puntos porcentuales sin bajar ningún caso, incluidos los de control.
