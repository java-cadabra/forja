---
type: Caso
title: "C1 · Especificación y modelo de los seis servicios y Camunda"
description: "Caso de control: tipos de elemento y de relación, los seis microservicios, Zeebe, Operate y Tasklist con su tecnología, metadatos y relaciones con tipo."
tags: [likec4, evals, specification, model, relaciones, control]
sources:
  - { resource: https://likec4.dev/dsl/specification/ }
  - { resource: https://likec4.dev/dsl/model/ }
  - { resource: https://likec4.dev/dsl/relationships/ }
  - { resource: https://likec4.dev/dsl/references/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C1 · Especificación y modelo de los seis servicios y Camunda

**Origen**: `docs/doc_arquitectura.md` de `sistema-reservas-viaje` (sección «Microservicios del Sistema» e «Infraestructura Camunda Platform 8»). Caso de control, fácil: un modelo sin skill debería sacarlo casi entero.

## Prompt
```text
Uso LikeC4 1.61.1. Quiero empezar a documentar la arquitectura de mi sistema de reservas
de viaje. Escríbeme un único archivo arquitectura.c4 con la specification y el model, y
explícame las decisiones.

El sistema:
- Un cliente (persona) que usa el sistema a través de servicio-reservas.
- Seis microservicios Spring Boot 3 con arquitectura hexagonal:
  servicio-clientes (9080), servicio-vuelos (9081), servicio-hoteles (9082),
  servicio-alquiler-coches (9083), servicio-pagos (9084) y servicio-reservas (9090).
  servicio-reservas es el orquestador: despliega los procesos BPMN y arranca las
  instancias en Zeebe.
- Camunda 8: Zeebe (motor, gRPC en 26500), Operate (8080) y Tasklist.
- Los otros cinco servicios son job workers de Zeebe: se suscriben por gRPC a sus tipos de
  tarea. Por ejemplo, servicio-vuelos atiende reservar-vuelo y cancelar-vuelo, y
  servicio-pagos procesar-pago, confirmar-reserva y marcar-reserva-advertencia.

Quiero que en el modelo quede el puerto de cada servicio y la lista de tipos de tarea que
atiende, que las llamadas gRPC de los workers se distingan de las demás relaciones y que
no tenga que repetir la tecnología en cada relación de ese tipo.
```

## Respuesta de referencia (para puntuar)
1. Una `specification` con los tipos de elemento (`element actor`, `element microservicio`…) y de relación (`relationship …`); un tipo de elemento puede llevar propiedades comunes (`technology`, `notation`, `style`) que el elemento puede sobrescribir (dsl/specification.md, dsl/model.md).
2. Elementos con la sintaxis `kind nombre` o `nombre = kind 'título' 'summary' 'tecnología'`, o con `technology` dentro del bloque; el nombre admite letras, dígitos, `-` y `_`, pero no puede empezar por dígito ni contener `.` (`servicio-alquiler-coches` es válido). Si hay tags, van los primeros dentro del bloque (dsl/model.md).
3. Un tipo de relación (p. ej. `relationship grpc { technology 'gRPC' … }`) usado con `-[grpc]->` o con `.grpc`: las relaciones heredan su `title`, `technology`, `description`, enlaces y estilo, pueden sobrescribirlos y los tags se combinan. En la forma corta de la relación el orden es `[título] [descripción] [tecnología]` (dsl/specification.md, dsl/relationships.md).
4. Puertos y tipos de tarea en `metadata { … }`: los valores son cadenas, booleanos o arrays de cadenas (`tareas ['reservar-vuelo', 'cancelar-vuelo']`); una clave repetida en el mismo bloque reúne sus valores en un array (dsl/model.md).
5. Zeebe, Operate y Tasklist anidados en un elemento `camunda`: sus nombres completamente cualificados son `camunda.zeebe`…, y desde fuera se pueden referenciar como `camunda.zeebe` (o `zeebe`, si es único en el modelo) (dsl/model.md, dsl/references.md).
6. *Extra*: usa `->` para las llamadas de petición y respuesta; `<->` crea una sola relación bidireccional y solo conviene cuando los dos lados inician la comunicación (dsl/relationships.md).

## Qué se mide
Rúbrica común. Caso de control: si la skill no mejora aquí, el resto de casos decide. Puntos clave: tipo de relación con propiedades heredadas, metadatos con arrays y reglas de los nombres.
