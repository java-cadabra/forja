---
type: Caso
title: "C5 · Vistas de contexto por servicio y sus predicados"
description: "Vistas con ámbito para cada servicio: qué incluyen *, x.*, x.** y x._, el orden de include y exclude, where sobre relaciones, with y grupos de predicados globales."
tags: [likec4, evals, views, predicates, where, with]
sources:
  - { resource: https://likec4.dev/dsl/views/predicates/ }
  - { resource: https://likec4.dev/dsl/views/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C5 · Vistas de contexto por servicio y sus predicados

**Origen**: `docs/doc_arquitectura.md` de `sistema-reservas-viaje` (comunicación entre servicios y con Zeebe, arquitectura hexagonal de cada servicio).

## Prompt
```text
Uso LikeC4 1.61.1. Modelo (recortado):

specification {
  element actor
  element microservicio
  element componente
  element sistema
  relationship grpc
  relationship rest
}
model {
  cliente = actor 'Cliente'
  camunda = sistema 'Camunda 8' {
    zeebe = componente 'Zeebe'
    operate = componente 'Operate'
  }
  reservas = microservicio 'servicio-reservas' {
    api = componente 'API REST'
    worker = componente 'Job workers'
    repo = componente 'Repositorio JPA'
  }
  vuelos = microservicio 'servicio-vuelos' {
    worker = componente 'Job workers'
  }
  cliente -[rest]-> reservas.api 'pide reserva'
  reservas.api -[grpc]-> camunda.zeebe 'arranca instancia'
  reservas.worker -[grpc]-> camunda.zeebe 'completa tareas'
  vuelos.worker -[grpc]-> camunda.zeebe 'completa tareas'
  reservas.api -> reservas.repo 'guarda'
  camunda.operate -> camunda.zeebe 'lee estado'
}

Quiero una vista de contexto por servicio. Para reservas he escrito esto y no sale lo que
espero (Operate sigue apareciendo y el with da error):

views {
  view reservas_ctx of reservas {
    exclude camunda.operate
    include *
    include reservas.worker -> with { color amber }
  }
}

Preguntas:
1. Dentro de esta vista, ¿qué diferencia exacta hay entre include *, include reservas.*,
   include reservas.** e include reservas._?
2. Quiero ver solo las relaciones gRPC hacia Zeebe, con la línea en ámbar.
3. ¿Por qué falla lo mío?
4. Tengo que repetir lo mismo (filtro gRPC y quitar Operate) en las seis vistas: ¿hay
   alguna forma de no copiarlo?
```

## Respuesta de referencia (para puntuar)
1. En una vista con ámbito (`view … of reservas`), `*` incluye el propio elemento, sus hijos y los elementos relacionados con ellos (con relaciones derivadas); en una vista sin ámbito, `*` son los elementos de nivel superior. `reservas.*` incluye todos los hijos; `reservas.**`, los descendientes **solo si** tienen relación con elementos visibles; `reservas._`, los hijos **solo si** tienen relación con elementos visibles (equivale a `include reservas` + `include -> reservas.* ->`) (dsl/views/predicates.md).
2. El orden importa: los predicados se aplican en el orden escrito y `exclude` solo afecta a lo incluido **antes**; por eso `exclude camunda.operate` debe ir después de `include *` (dsl/views/predicates.md).
3. `with` solo se puede aplicar a relaciones con extremos conocidos (dirigidas `a -> b` o `a <-> b`, también `* -> *`), no a la saliente `reservas.worker ->`; y `with` solo va dentro de `include` (dsl/views/predicates.md).
4. Filtrar por tipo de relación: `* -[grpc]-> camunda.zeebe` (o `* .grpc camunda.zeebe`), o un predicado de relación con `where kind is grpc`; con predicados de relación, `where` se aplica a las relaciones. Si se combinan, `where` va antes de `with { color amber }` (dsl/views/predicates.md).
5. Para no repetir: un `predicateGroup` en el bloque `global` y `global predicate nombre` en cada vista (su posición también cuenta), o una vista base y `view x extends base`, que hereda predicados, estilos y ámbito y aplica los suyos después (dsl/views/predicates.md, dsl/views/index.md).
6. *Extra*: dentro de una vista con ámbito los nombres se resuelven en el ámbito del elemento (`include api` es `reservas.api`), y esa vista pasa a ser la predeterminada del elemento para la navegación (dsl/views/index.md).

## Qué se mide
Rúbrica común. Puntos clave: la semántica exacta de `.**` y `._`, el orden de `exclude` y que `with` no vale en predicados salientes.
