---
type: Caso
title: "C8 · Cambiar el proceso de reserva con reservas en curso"
description: "Migrar instancias de proceso-principal a una versión nueva con la reserva a medias: tareas activas, gateway paralelo que espera, compensación de un vuelo ya reservado, mensajes con el mismo nombre y un cambio que no se puede migrar."
tags: [camunda, evals, migracion, instancias, compensacion, user-task]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-migration/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-modification/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-creation/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C8 · Cambiar el proceso de reserva con reservas en curso

**Origen**: `proceso-principal.bpmn` de `servicio-reservas`, en `sistema-reservas-viaje`. El subproceso de reserva va embebido ahí; `subproceso-reserva.bpmn` se despliega, pero nadie lo llama. Los cambios de la versión 2 son inventados para el caso.

## Prompt
```text
Uso Camunda 8.10. En proceso-principal (versión 1) la reserva va en un subproceso embebido.
Recortado:

<bpmn:process id="proceso-principal">
  ...
  <bpmn:subProcess id="subprocess-proceso-reserva">
    gateway-inicio-paralelo abre tres ramas:
      introducir-datos-vuelo -> reservar-vuelo -[flujo-vuelo-completado]-> gateway-fin-paralelo
      introducir-datos-hotel -> reservar-hotel -[flujo-hotel-completado]-> gateway-fin-paralelo
      introducir-datos-coche -> reservar-coche -[flujo-coche-completado]-> gateway-fin-paralelo
    introducir-* son user tasks con <zeebe:userTask />; reservar-* son service tasks.
    Cada reservar-* tiene un boundary event de compensación (evento-compensacion-vuelo,
    evento-compensacion-hotel, evento-compensacion-coche) que lleva a cancelar-vuelo, etc.

    Subproceso de evento que no interrumpe, start event actualizar-tarjeta-inicio,
    mensaje "tarjeta-proporcionada"
  </bpmn:subProcess>
  ...
  Subproceso de evento que no interrumpe, en el nivel del proceso, start event
  compensacion-manual-inicio, mensaje "compensar-reserva": compensa vuelo, hotel y coche
</bpmn:process>

Tengo unas 40 reservas a medias. Una típica está así: el vuelo ya está reservado y su rama
espera en gateway-fin-paralelo; el job de reservar-hotel está creado y sin completar; y la tarea
introducir-datos-coche la tiene abierta Ana, que se la reasignó (en el BPMN, assignee="demo").

La versión 2 cambia esto, con los demás ids y los nombres de los mensajes iguales:
a) Nueva service task asignar-asientos entre reservar-vuelo y gateway-fin-paralelo, con su
   boundary event de compensación (evento-compensacion-asientos -> liberar-asientos). Los flujos
   quedan: reservar-vuelo -[flujo-vuelo-a-asientos]-> asignar-asientos
   -[flujo-asientos-completado]-> gateway-fin-paralelo. Ya no existe flujo-vuelo-completado.
b) El tipo de job de reservar-hotel pasa de "reservar-hotel" a "reservar-hotel-v2".
c) introducir-datos-coche usa otro formulario y assignee="gestor-coches".

Quiero que las reservas en curso sigan en la versión 2:
1. ¿Qué plan de migración uso para la reserva típica? Escribe la lista de origen -> destino
   completa y explica qué pasa si se me olvida algo.
2. Después de migrar, ¿qué worker atiende ese hotel? ¿Qué ve Ana en su tarea?
3. Si más tarde falla el pago y llega "compensar-reserva", ¿se cancela el vuelo? ¿Y los
   asientos?
4. Para una versión 3 pensaba meter introducir-datos-coche y reservar-coche dentro de un
   subproceso embebido nuevo. ¿Podré migrar igual reservas como la de Ana? Si no, ¿qué hago?
```

## Respuesta de referencia (para puntuar)
1. Todo elemento activo necesita su mapeo: `subprocess-proceso-reserva`, `reservar-hotel` e `introducir-datos-coche`, cada uno al suyo. Si falta alguno, la migración se rechaza entera y la instancia se queda como estaba (es transaccional). El proceso no hace falta mapearlo (components/concepts/process-instance-migration.md).
2. El gateway paralelo que espera también se mapea, junto con el flujo ya recorrido: `gateway-fin-paralelo` → `gateway-fin-paralelo` y `flujo-vuelo-completado` → `flujo-asientos-completado`. El gateway de destino debe tener al menos tantos flujos de entrada como el de origen. Esa reserva no pasa por `asignar-asientos` (components/concepts/process-instance-migration.md).
3. La migración no recrea jobs ni user tasks, ni vuelve a evaluar expresiones o entradas: el job del hotel sigue siendo de tipo `reservar-hotel`, así que el worker antiguo tiene que seguir en marcha (o se usa la modificación de la instancia para terminar y reactivar la tarea, que crea otro job). La tarea de Ana sigue asignada a ella, con los valores que tenía, no a `gestor-coches` (components/concepts/process-instance-migration.md).
4. Compensación: hay que mapear `evento-compensacion-vuelo` a sí mismo para conservar su suscripción; sin mapeo se cierra, y como `reservar-vuelo` ya terminó **no se abre otra**, con lo que el vuelo no se cancelaría. Los asientos no se liberan, porque en esa reserva `asignar-asientos` no llega a ejecutarse (components/concepts/process-instance-migration.md).
5. Los start events de mensaje `actualizar-tarjeta-inicio` y `compensacion-manual-inicio` también se mapean: cuando el evento de destino tiene el mismo nombre de mensaje, el mapeo es obligatorio, porque no se puede volver a crear la suscripción (components/concepts/process-instance-migration.md).
6. La versión 3 no se puede aplicar a la reserva de Ana: un elemento activo no puede pasar a estar dentro de un subproceso añadido. Opciones: dejar esas reservas en su versión y usar la nueva para las que empiecen después, o cancelar la instancia y volver a crearla ejecutando un segmento del proceso, con claves nuevas (components/concepts/process-instance-migration.md, components/concepts/process-instance-creation.md).
7. *Extra*: probar el plan antes en un clúster que no sea de producción o con Camunda Process Test, y migrar en pasos pequeños (components/concepts/process-instance-migration.md).

## Qué se mide
Rúbrica común. Puntos clave: el flujo ya recorrido hasta el gateway, la suscripción de compensación del vuelo ya reservado, los mensajes con el mismo nombre y que el job conserva su tipo.
