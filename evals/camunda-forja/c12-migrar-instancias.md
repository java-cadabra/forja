---
type: Caso
title: "C12 · Migrar reservas en marcha a otra versión del proceso"
description: "Plan de migración para instancias con un subproceso, un join paralelo a medias, un temporizador, un mensaje y un job cuyo tipo cambia."
tags: [camunda, evals, migracion-instancias, bpmn]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-migration/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-modification/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C12 · Migrar reservas en marcha a otra versión del proceso

**Origen**: el subproceso `subprocess-proceso-reserva` de `proceso-principal.bpmn` en servicio-reservas (ramas de vuelo, hotel y coche, join `gateway-fin-paralelo` y mensaje `tarjeta-proporcionada`). Son supuestos el temporizador de la tarea de hotel, que la versión 3 no tuviera la compensación del vuelo ni la del coche, los cambios de la versión 4 y el borrador de la versión 5.

## Prompt
```text
Uso Camunda 8.10. Tengo unas 200 instancias en marcha de la versión 3 de "proceso-principal" y acabo de desplegar la versión 4. Todas están en el mismo punto, dentro de un subproceso embebido:

<bpmn:subProcess id="subprocess-proceso-reserva">
  <bpmn:parallelGateway id="gateway-inicio-paralelo" />
  <!-- rama vuelo --> <bpmn:serviceTask id="reservar-vuelo" />
  <!-- rama hotel --> <bpmn:userTask id="introducir-datos-hotel" />
                      <bpmn:boundaryEvent id="limite-hotel" attachedToRef="introducir-datos-hotel"> temporizador P7D </bpmn:boundaryEvent>
                      <bpmn:serviceTask id="reservar-hotel" />
  <!-- rama coche --> <bpmn:serviceTask id="reservar-coche" />   (zeebe:taskDefinition type="reservar-coche")
  <bpmn:parallelGateway id="gateway-fin-paralelo" />   (entradas: flujo-vuelo-completado, flujo-hotel-completado, flujo-coche-completado)
  <bpmn:subProcess id="subproceso-actualizar-tarjeta" triggeredByEvent="true">
    <bpmn:startEvent id="actualizar-tarjeta-inicio" isInterrupting="false"> mensaje "tarjeta-proporcionada" </bpmn:startEvent>
  </bpmn:subProcess>
</bpmn:subProcess>

Estado de cada instancia: "reservar-vuelo" ha terminado y su token espera en "gateway-fin-paralelo"; "introducir-datos-hotel" lleva 5 días activa; "reservar-coche" está activa con su job creado y sin completar.

Cambios de la versión 4 (los demás id no cambian):
- El subproceso pasa a llamarse "subproceso-reserva-viaje".
- El temporizador "limite-hotel" pasa de P7D a P14D.
- "reservar-coche" usa ahora type="reservar-coche-v2".
- "reservar-vuelo" y "reservar-coche" tienen un evento de borde de compensación nuevo, con sus tareas "cancelar-vuelo" y "cancelar-coche".
- El mensaje "tarjeta-proporcionada" y su subproceso de evento siguen igual.

1. Escribe las instrucciones de mapeo (origen -> destino) que necesita el plan de migración. ¿Hay que mapear también el id del proceso?
2. ¿Qué pongo en el plan para que el temporizador del hotel conserve los 2 días que le quedan? ¿Y si prefiero que empiece de cero con los 14 días?
3. Después de migrar, ¿qué worker recibirá el job del coche, el de "reservar-coche" o el de "reservar-coche-v2"? Si no es el que quiero, ¿cómo lo arreglo?
4. Si después de migrar el pago falla y se lanza la compensación, ¿se cancelarán el vuelo y el coche?
5. En un borrador de la versión 5 hemos metido "introducir-datos-hotel" y "reservar-hotel" dentro de un subproceso embebido nuevo. ¿Podré migrar a ella estas mismas instancias? ¿Qué pasará con cada instancia si lo intento y qué alternativa tengo?
```

## Respuesta de referencia (para puntuar)
1. Mapeos: `subprocess-proceso-reserva` -> `subproceso-reserva-viaje`, `introducir-datos-hotel` -> `introducir-datos-hotel` y `reservar-coche` -> `reservar-coche`. Todo elemento activo necesita su mapeo, también el subproceso y aunque el id no cambie; el id del proceso no hace falta mapearlo. (`components/concepts/process-instance-migration.md`)
2. El join que ya ha recibido un token también se mapea: `gateway-fin-paralelo` -> `gateway-fin-paralelo` y el flujo de secuencia ya tomado, `flujo-vuelo-completado` -> `flujo-vuelo-completado`. El join de destino debe tener al menos tantas entradas como el de origen. (`components/concepts/process-instance-migration.md`)
3. Los eventos de captura se deciden con el mapeo. Con `limite-hotel` -> `limite-hotel` se migra la suscripción y se conservan los 2 días restantes, aunque el destino diga P14D. Sin ese mapeo, se cierra la suscripción y se abre otra con los 14 días completos. `actualizar-tarjeta-inicio` -> `actualizar-tarjeta-inicio` sí es obligatorio, porque el evento de mensaje conserva el mismo nombre de mensaje y no se puede volver a crear. (`components/concepts/process-instance-migration.md`)
4. El job del coche mantiene el tipo `reservar-coche`: la migración no recrea los jobs, ni reevalúa expresiones, ni vuelve a aplicar los mapeos de entrada. Para tener un job `reservar-coche-v2` se usa la modificación de la instancia: terminar la tarea y activarla de nuevo, lo que da claves nuevas al elemento y al job. (`components/concepts/process-instance-migration.md`)
5. El vuelo no se cancelará: al añadir un evento de borde de compensación no se abre suscripción para las actividades que ya habían terminado. El coche sí, porque seguía activo y su suscripción se crea cuando se complete. (`components/concepts/process-instance-migration.md`)
6. A la versión 5 no se puede: no se migra un elemento activo que queda anidado en un subproceso nuevo. La orden se rechaza y la instancia queda como estaba, porque la migración es transaccional (todos los elementos activos o ninguno). La alternativa es cancelar la instancia y recrearla ejecutando un segmento del proceso, con claves nuevas. (`components/concepts/process-instance-migration.md`)
7. *Extra*: en la modificación del punto 4 se aplican primero las activaciones y después las terminaciones, y si una instrucción no se puede aplicar se rechaza la orden entera. (`components/concepts/process-instance-modification.md`)

## Qué se mide
Rúbrica común. Si el plan incluye lo que se suele olvidar (subproceso, join, flujo ya tomado y evento de mensaje), si sabe que mapear o no un temporizador cambia su duración y si distingue migrar de modificar.
