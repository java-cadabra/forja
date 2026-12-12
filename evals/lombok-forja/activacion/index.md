---
type: Resultados
title: "Activación de la description de lombok-1"
description: "Si la description de la skill lombok-1 hace que Claude la cargue cuando toca: 20 peticiones (10 sí, 10 no), medición de la actual y bucle de mejora acotado de skill-creator (2026-11-15)."
tags: [lombok, evals, skill, description]
sources:
  - { resource: eval_set.json }
  - { resource: resultado-bucle.json }
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# Activación de la description de lombok-1

Con `skill-creator` (`run_eval.py` y `run_loop.py`), Opus 5.5 y `claude -p` desde una carpeta vacía: la skill se ofrece como comando de proyecto, sin los `paths` de meta-harness. [Peticiones](eval_set.json): 10 en las que debe activarse y 10 parecidas en las que no. Una petición cuenta como activada si lo hace en la mitad o más de sus ejecuciones.

| Medición | Ejecuciones por petición | Positivas activadas | Negativas sin activar |
|---|---|---|---|
| `description` actual (`run_eval.py`) | 3 | 3 de 10 (cada una 1 de 3) | 10 de 10 |
| `description` actual (vuelta 1 del bucle) | 2 | 1 de 10 | 10 de 10 |
| `description` propuesta (vuelta 2 del bucle) | 2 | 3 de 10 | 10 de 10 |

**Lectura**: ninguna negativa activa la skill; las positivas casi nunca, con cualquiera de las dos `description`. La diferencia entre la actual y la propuesta (1 o 3 de 10) cae dentro del ruido de 2 ejecuciones, y la propuesta nombra los casos de las peticiones (riesgo de hacerla a medida). Claude contesta de memoria lo que cree saber de Lombok: el límite no está en la redacción. En los proyectos con meta-harness la cargan los `paths` (`*.java`, `pom.xml`, `lombok.config`…). [Resultado completo del bucle](resultado-bucle.json).
