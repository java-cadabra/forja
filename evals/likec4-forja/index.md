---
type: Índice
title: "Evals de LikeC4"
description: "Casos para medir la skill oficial likec4-dsl frente a no llevar skill, con el sistema de reservas de viaje del autor."
tags: [likec4, evals, skill]
sources:
  - { resource: rubrica.md }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# Evals de LikeC4

- [Rúbrica](rubrica.md)
- [Resultados](resultados.md) (iteración 1: la oficial sube 21,9 puntos, pero se queda en el 69 %; iteración 2: con `likec4-1`, del 36,8 % al 100 %)

## Casos

| Caso | Tema | Páginas |
|---|---|---|
| [C1](c1-modelo-servicios.md) | Control: especificación y modelo de los seis servicios y Camunda | dsl/specification, dsl/model, dsl/relationships, dsl/references |
| [C2](c2-saga-vista-dinamica.md) | La saga de reserva como vista dinámica de secuencia | dsl/views/dynamic, dsl/views/index |
| [C3](c3-despliegue-compose.md) | El despliegue con docker-compose | dsl/deployment/model, dsl/deployment/views, dsl/views/predicates |
| [C4](c4-varios-archivos.md) | El modelo repartido en una carpeta por servicio | dsl/intro, dsl/model, dsl/extend, dsl/references, config/index, config/multi-projects |
| [C5](c5-predicados-vistas.md) | Vistas de contexto por servicio y sus predicados | dsl/views/predicates, dsl/views/index |
| [C6](c6-cli-ci.md) | La CLI de LikeC4 en GitHub Actions | tooling/cli, tooling/github, guides/validate-your-model, guides/publish |
| [C7](c7-extend-metadatos.md) | extend de elementos y relaciones y la fusión de metadatos | dsl/extend, dsl/model, dsl/diff, tooling/model-api/reference |
| [C8](c8-model-api-script.md) | Un script con la API del modelo y el modelo tipado | tooling/model-api/index, tooling/model-api/reference, tooling/code-generation/model, tooling/cli, guides/validate-your-model |
| [C9](c9-vista-dinamica-pago.md) | Iteración 2: el subproceso de pago como vista de secuencia con bloques | dsl/views/dynamic, dsl/markdown-links |
| [C10](c10-despliegue-entornos.md) | Iteración 2: despliegue en dos entornos, docker-compose y Kubernetes | dsl/deployment/model, dsl/deployment/views, dsl/extend |
| [C11](c11-proyectos-compartidos.md) | Iteración 2: un proyecto por equipo con la especificación compartida | config/index, config/multi-projects, dsl/references, tooling/cli |
| [C12](c12-pipeline-publicar.md) | Iteración 2: pipeline que valida en cada PR y publica en GitHub Pages | tooling/cli, tooling/github, guides/publish, guides/validate-your-model |
| [C13](c13-extend-diff.md) | Iteración 2: un diff que añade fidelización y retira las notificaciones por correo | dsl/diff, dsl/extend, tooling/cli |

Resultados de las tres iteraciones en [resultados.md](resultados.md); la iteración 3 repite C9 a C13 con la combinada `likec4-forja` (iteracion-3/).
