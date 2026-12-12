---
type: Caso
title: "C10 · Despliegue en dos entornos: docker-compose y Kubernetes"
description: "El despliegue de sistema-reservas-viaje en local (docker-compose) y en Kubernetes (doc_deployment.md): nodos, instancias y réplicas, extend de nodos, vista de despliegue con grupos, with, estilos y filtros."
tags: [likec4, evals, despliegue, vistas]
sources:
  - { resource: https://likec4.dev/dsl/deployment/model/ }
  - { resource: https://likec4.dev/dsl/deployment/views/ }
  - { resource: https://likec4.dev/dsl/extend/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C10 · Despliegue en dos entornos: docker-compose y Kubernetes

**Origen**: `docker-compose.yml`, `docker-compose-camunda.yml` y `docs/doc_deployment.md` (namespace, Helm de Camunda, `servicio-clientes` con `replicas: 3`) de `sistema-reservas-viaje`, recortados. Caso de la iteración 2: escrito después de la skill, que no lo ha visto.

## Prompt
```text
Uso LikeC4 1.61.1. Ya tengo el modelo lógico: sistema 'reservas' con los servicios clientes,
vuelos, hoteles, coches, pagos y orquestador (servicio-reservas), y camunda (Zeebe) con
elasticsearch y connectors. Ahora quiero el modelo de despliegue con dos entornos:

- local: un portátil con Docker Compose; un contenedor por servicio y la pila de Camunda
  (camunda, connectors, elasticsearch) de docker-compose-camunda.yml.
- k8s: un clúster de Kubernetes con un namespace; Camunda instalado con Helm en el namespace;
  servicio-clientes con 3 réplicas (los demás con una); un Ingress nginx delante.

Quiero además:
1. El entorno k8s en su propio archivo (despliegue/k8s.c4) y el namespace en otro
   (despliegue/k8s/namespace.c4).
2. Que las 3 réplicas de clientes se vean como tres cajas y que cada una diga "réplica N".
3. Una relación propia del despliegue: elasticsearch de k8s replica con el de local (solo
   tiene sentido aquí), y luego en otro archivo añadirle metadatos a esa relación.
4. Una vista de despliegue de k8s con un grupo 'Microservicios' alrededor de las seis
   instancias y otro 'Camunda' alrededor de la pila de Camunda; pinta en rojo pagos usando
   include pagos with { color red }, reutiliza el estilo global 'criticos' que ya tengo en
   views, y que se vean el clúster y el namespace aunque solo incluya instancias.
5. Un filtro: solo las relaciones cuyo origen tenga el tag #critico, que he puesto en el nodo
   del namespace.

Escribe la especificación, el bloque deployment y la vista, y dime qué de lo que pido no funcionará como espero.
```

## Respuesta de referencia (para puntuar)
1. Tipos con `deploymentNode` en `specification` (admiten estilo, `notation`, `technology`). `instanceOf` crea la instancia con el **mismo nombre que el elemento lógico** salvo que se le dé otro; como los nombres son únicos dentro del nodo padre, las tres réplicas necesitan nombre propio (`clientes1 = instanceOf reservas.clientes`…), y cada instancia puede sobrescribir `title`, `technology`, `icon` y `style`. Se puede desplegar en cualquier nivel, no solo en nodos hoja (dsl/deployment/model).
2. `extend` de nodos en otro archivo, como en el modelo lógico: el nodo extendido se referencia por su **nombre completamente cualificado** (`extend k8s.cluster { … }`) (dsl/deployment/model, dsl/extend).
3. Las relaciones de despliegue entre instancias (`k8s.….elasticsearch -> local.….elasticsearch 'replica'`, con tipo y propiedades como las lógicas, `<->` si se comunican los dos) son válidas, pero **extender relaciones solo se admite en el modelo lógico**: la relación de despliegue no se puede extender, los metadatos van en su definición (dsl/deployment/model, dsl/extend).
4. En las vistas de despliegue, el `with` de un **elemento** solo admite `navigateTo`: `include pagos with { color red }` se ignora (un `with` sin `navigateTo` no incluye nada); hay que usar `style … { color red }`. Los estilos compartidos del bloque `views`, los estilos globales y los grupos de predicados globales **no se admiten**. El `with` de las **relaciones** sí funciona. Para ver clúster y namespace: `includeAncestors true` (dsl/deployment/views).
5. Grupos de despliegue (`group 'Microservicios' { color …; include … }`): los miembros tienen que **compartir el mismo padre de despliegue**; si las instancias están en nodos distintos se notifica error aunque los padres no se vean o tengan un ancestro común (grupos separados dentro de cada contenedor). Se insertan dentro del padre visible común, también los ancestros de `includeAncestors`; dentro no se admiten grupos de predicados compartidos ni estilos (dsl/deployment/views).
6. *Extra*: los **tags no se heredan** de los nodos padre: el `#critico` del namespace no lo tienen sus instancias; las instancias combinan los tags del modelo y los del despliegue, y los metadatos del despliegue sustituyen a los del elemento lógico (dsl/deployment/views).

## Qué se mide
Rúbrica común. Puntos clave: nombres de instancias repetidas, que no se extienden relaciones de despliegue, el `with` limitado a `navigateTo`, sin estilos globales, el padre común de los grupos y que los tags no se heredan.
