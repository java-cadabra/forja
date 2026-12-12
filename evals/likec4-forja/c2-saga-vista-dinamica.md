---
type: Caso
title: "C2 · La saga de reserva como vista dinámica"
description: "La saga de servicio-reservas (vuelo, hotel y coche en paralelo, pago y compensaciones) como vista dinámica en variante de secuencia: bloques de control de flujo, respuestas, notas y elementos hoja."
tags: [likec4, evals, dynamic-view, sequence, saga]
sources:
  - { resource: https://likec4.dev/dsl/views/dynamic/ }
  - { resource: https://likec4.dev/dsl/views/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C2 · La saga de reserva como vista dinámica

**Origen**: `docs/doc_procesos_bpmn.md` de `sistema-reservas-viaje` (subprocesos de reserva y de pago, compensaciones) y `bpmn/proceso-principal.bpmn`.

## Prompt
```text
Uso LikeC4 1.61.1. Ya tengo este modelo (recortado):

model {
  cliente = actor 'Cliente'
  reservas = microservicio 'servicio-reservas'
  vuelos = microservicio 'servicio-vuelos'
  hoteles = microservicio 'servicio-hoteles'
  coches = microservicio 'servicio-alquiler-coches'
  pagos = microservicio 'servicio-pagos'
  camunda = sistema 'Camunda 8' {
    zeebe = motor 'Zeebe'
    operate = herramienta 'Operate'
    tasklist = herramienta 'Tasklist'
  }
}

Quiero una vista de la saga de reserva como diagrama de secuencia, con Camunda como un
participante más (no quiero ver sus piezas internas). El flujo:
1. El cliente pide la reserva a reservas, que arranca la instancia del proceso en Camunda.
2. Camunda lanza a la vez reservar-vuelo, reservar-hotel y reservar-coche; cada servicio
   le devuelve su resultado.
3. Camunda pide el pago a pagos.
4. Si el pago va bien, reservas confirma al cliente. Si falla, Camunda lanza las
   compensaciones (cancelar vuelo, hotel y coche) y reservas avisa al cliente.
En cada paso de compensación quiero una nota que explique que es una compensación BPMN.
Los participantes, de izquierda a derecha: cliente, reservas, Camunda, vuelos, hoteles,
coches, pagos. Y que no salgan Operate ni Tasklist (pon un exclude por si acaso).
Escribe la vista.
```

## Respuesta de referencia (para puntuar)
1. `dynamic view nombre { … }` con `variant sequence`; la variante de secuencia **solo admite conexiones con elementos hoja**, así que Camunda tiene que aparecer como `camunda.zeebe`, no como `camunda`, que tiene hijos (dsl/views/dynamic.md).
2. Lo que ocurre a la vez va en `parallel { … }` (o `par { … }`); un bloque paralelo no puede ir directamente dentro de otro paralelo. Los bloques de control de flujo son experimentales (dsl/views/dynamic.md).
3. El éxito o el fallo del pago con `alt { when '…' { … } else '…' { … } }` (`if` es alias de `when`; las ramas solo dentro de `alt`), o con `try { … } catch '…' { … }`; los bloques se anidan (las compensaciones pueden ir en un `parallel` dentro de la rama) (dsl/views/dynamic.md).
4. Las respuestas con `<-` (`camunda.zeebe <- vuelos 'resultado'`) o con pasos continuos `A -> B -> A`; un paso sin título toma el del modelo; las notas van en el bloque del paso: `camunda.zeebe -> vuelos 'cancelar-vuelo' { notes '…' }`, con Markdown entre comillas triples (dsl/views/dynamic.md).
5. El orden de los participantes se fija con `include cliente, reservas, camunda.zeebe, …` (puede fijar solo una parte; el resto sale de los pasos). Una vista dinámica **no admite `exclude`**: sobra, porque solo aparecen los elementos de los pasos y los de `include` (dsl/views/dynamic.md).
6. *Extra*: un paso puede llevar `navigateTo` a otra vista dinámica (p. ej., el detalle del subproceso de pago); la variante por defecto es `diagram` (dsl/views/dynamic.md).

## Qué se mide
Rúbrica común. Puntos clave: la regla de los elementos hoja en la secuencia, que `exclude` no existe en las vistas dinámicas y la sintaxis exacta de `parallel`, `alt`/`when`/`else` y `notes`.
