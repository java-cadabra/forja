---
type: Caso
title: "C4 · El modelo repartido en una carpeta por servicio"
description: "Un archivo de modelo en la carpeta de cada servicio: fusión de los bloques, extend, ámbito y nombres completamente cualificados entre archivos, y qué cambia al convertir cada carpeta en un proyecto con likec4.config.json e import."
tags: [likec4, evals, multi-archivo, references, extend, proyectos, config]
sources:
  - { resource: https://likec4.dev/dsl/intro/ }
  - { resource: https://likec4.dev/dsl/model/ }
  - { resource: https://likec4.dev/dsl/extend/ }
  - { resource: https://likec4.dev/dsl/references/ }
  - { resource: https://likec4.dev/config/ }
  - { resource: https://likec4.dev/config/multi-projects/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C4 · El modelo repartido en una carpeta por servicio

**Origen**: la estructura de módulos Maven de `sistema-reservas-viaje` (`servicio-*/`, uno por microservicio) y `docs/doc_arquitectura.md` (arquitectura hexagonal de cada servicio).

## Prompt
```text
Uso LikeC4 1.61.1. Quiero que cada equipo mantenga el modelo de su servicio junto a su
código. Mi idea:

docs/arquitectura/landscape.c4    -> specification, cliente, camunda (con zeebe dentro)
                                     y los seis microservicios vacíos
servicio-reservas/arquitectura/model.c4
servicio-vuelos/arquitectura/model.c4
... (uno por servicio)
infra/camunda.c4                  -> los conectores de Camunda

Todos los servicios tienen dentro un componente api y un componente worker. En
servicio-reservas/arquitectura/model.c4 he escrito:

model {
  reservas = microservicio 'servicio-reservas' {
    api = componente 'API REST'
    worker = componente 'Job workers'
  }
  worker -> zeebe 'completa tareas'
  api -> vuelos.api 'consulta disponibilidad'
}

y en servicio-vuelos/arquitectura/model.c4:

model {
  vuelos = microservicio 'servicio-vuelos' {
    api = componente 'API REST'
    worker = componente 'Job workers'
  }
}

En infra/camunda.c4 he puesto: model { conectores = servicio 'Connectors' } y quiero que
quede dentro de camunda.

Preguntas: ¿esto funciona tal cual? ¿Puedo definir reservas en landscape.c4 y otra vez en
su carpeta? ¿Cómo meto los conectores dentro de camunda desde otro archivo? Y estoy
pensando en poner un likec4.config.json en cada carpeta servicio-*/arquitectura para que
cada equipo tenga su propio proyecto y compartir la specification: ¿qué cambiaría?
```

## Respuesta de referencia (para puntuar)
1. Todos los archivos `.c4`/`.likec4` se fusionan en un único modelo y puede haber varios bloques `specification`, `model` y `views`, pero un elemento no se define dos veces: para añadir hijos a un elemento definido en otro archivo se usa `extend` (`extend camunda { conectores = servicio 'Connectors' }`), o se define el servicio solo en su carpeta (dsl/intro.md, dsl/extend.md, dsl/model.md).
2. El elemento extendido se referencia por su **nombre completamente cualificado** (`extend camunda.zeebe`, no `extend zeebe`), y dentro de `extend` se hereda el ámbito del destino, así que sus hijos se referencian por el nombre corto (dsl/extend.md).
3. `worker -> zeebe` en el ámbito de `model` **falla** («Could not resolve reference»): hay un `worker` en cada servicio y un nombre ambiguo no es visible fuera. Hay que moverla dentro del bloque de `reservas` o escribir `reservas.worker`. `zeebe` sí resuelve si es único en todo el modelo, porque los elementos «suben» a los ámbitos superiores mientras sean únicos (hoisting) (dsl/references.md).
4. `vuelos.api` resuelve aunque esté en otro archivo: los elementos de nivel superior son globales y los anidados se referencian por su FQN (se pueden omitir partes si sigue siendo único, con riesgo al refactorizar) (dsl/references.md).
5. Sin archivo de configuración todo es el proyecto `default`. Con un `likec4.config.json` por carpeta, cada carpeta es un proyecto (`name` único, distinto de `default`, sin `.`, `@` ni `#`) y los archivos de otro proyecto ya no se ven: hay que usar `import { vuelos } from 'vuelos'`, que **solo importa elementos de nivel superior del modelo**, con los proyectos cargados en el mismo espacio de trabajo. `landscape.c4` quedaría fuera de los proyectos de servicio (config/index.md, config/multi-projects.md).
6. *Extra*: la specification compartida se incluye con `"include": { "paths": ["../../docs/arquitectura"] }` (rutas relativas a la carpeta del proyecto; `maxDepth` 3 y `fileThreshold` 30 por defecto), preferible a los enlaces simbólicos (config/index.md, config/multi-projects.md).

## Qué se mide
Rúbrica común. Puntos clave: la referencia ambigua `worker`, `extend` con FQN y que `import` solo trae elementos de nivel superior.
