---
type: Caso
title: "C3 · El despliegue con docker-compose"
description: "Los dos docker-compose del sistema (Camunda e infraestructura, y los seis servicios) como modelo de despliegue con deploymentNode e instanceOf, y su vista de despliegue con with, includeAncestors y grupos."
tags: [likec4, evals, deployment, docker-compose, deployment-view]
sources:
  - { resource: https://likec4.dev/dsl/deployment/model/ }
  - { resource: https://likec4.dev/dsl/deployment/views/ }
  - { resource: https://likec4.dev/dsl/views/predicates/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C3 · El despliegue con docker-compose

**Origen**: `docker-compose-camunda.yml` y `docker-compose.yml` de `sistema-reservas-viaje` y `docs/doc_deployment.md` (opción Docker Compose).

## Prompt
```text
Uso LikeC4 1.61.1. Tengo el modelo lógico hecho: los seis microservicios en el nivel
superior (clientes, vuelos, hoteles, coches, pagos, reservas) y camunda = sistema con
hijos zeebe, operate y tasklist; además elasticsearch = baseDatos y conectores = servicio.

Ahora quiero el despliegue local en mi portátil:
- docker-compose-camunda.yml levanta tres contenedores: camunda (imagen camunda/camunda,
  que lleva Zeebe, Operate y Tasklist), connectors y elasticsearch, en la red
  camunda-platform.
- docker-compose.yml levanta los seis servicios (imágenes reservas/servicio-*:latest) y
  se une a esa red como externa.
Quiero un nodo por cada archivo compose dentro de un nodo para el host Docker.

Luego una vista de despliegue en la que:
- los contenedores de Camunda salgan en rojo; pensaba poner
  include portatil.camunda.** with { color red }, como en las vistas normales;
- aunque solo incluya las instancias de los servicios, se vean el host y el nodo de
  cada compose;
- haya un group 'Camino crítico de la saga' con el contenedor camunda (del primer compose)
  y servicio-reservas (del segundo).
Ah, y Camunda replica sus datos en elasticsearch: esa relación solo tiene sentido en el
despliegue, no en el modelo lógico. Escríbelo todo.
```

## Respuesta de referencia (para puntuar)
1. Los tipos de nodo se declaran en la `specification` con `deploymentNode` (pueden llevar `style`, `technology`, `notation`), y el modelo va en un bloque `deployment { … }` con nodos anidados; los nombres de nodo son únicos dentro de su padre (dsl/deployment/model.md).
2. `instanceOf reservas` crea una instancia que, por defecto, se llama como el elemento (`portatil.app.reservas`); con `nombre = instanceOf x` se le da otro nombre (necesario para dos instancias del mismo elemento). Se puede desplegar en cualquier nivel, no solo en nodos hoja. La instancia hereda propiedades y estilos del elemento y los puede sobrescribir en su bloque (`title`, `technology`, `icon`, `style`) (dsl/deployment/model.md).
3. El despliegue hereda las relaciones del modelo lógico; las propias del despliegue (Camunda → elasticsearch) se escriben dentro de `deployment` entre instancias, con tipo y propiedades como las lógicas, y también hacia elementos anidados de una instancia (dsl/deployment/model.md).
4. En una vista de despliegue, `with` en un predicado de elemento **solo admite `navigateTo`**: el resto se ignora y un `with` sin `navigateTo` no incluye nada. El color se cambia con una regla `style portatil.camunda { color red }`. Tampoco se admiten los estilos compartidos del bloque `views`, los globales ni los grupos de predicados globales (dsl/deployment/views.md).
5. Para que aparezcan el host y los nodos de los compose: `includeAncestors true` (o incluirlos con `include portatil.**`, por ejemplo) (dsl/deployment/views.md).
6. El grupo pedido **da error**: en las vistas de despliegue los miembros de un grupo tienen que compartir el mismo padre de despliegue, y `camunda` y `reservas` cuelgan de nodos distintos; hay que hacer un grupo dentro de cada nodo compose (dsl/deployment/views.md).

## Qué se mide
Rúbrica común. Puntos clave: que `with { color … }` no funciona en despliegue, el padre compartido de los grupos de despliegue y el nombre por defecto de las instancias.
