---
type: Caso
title: "C9 · El subproceso de pago como vista de secuencia con bloques"
description: "El subproceso de pago de sistema-reservas-viaje (tarjeta rechazada, reintentos, compensación) como vista dinámica de secuencia: marcos, anidamiento, pasos de vuelta, notas, orden de actores y lo que no admite."
tags: [likec4, evals, vistas-dinamicas, secuencia]
sources:
  - { resource: https://likec4.dev/dsl/views/dynamic/ }
  - { resource: https://likec4.dev/dsl/markdown-links/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C9 · El subproceso de pago como vista de secuencia con bloques

**Origen**: `bpmn/subproceso-pago.bpmn` y `docs/doc_procesos_bpmn.md` (flujo con error de pago, mensaje `compensar-reserva`) de `sistema-reservas-viaje`, adaptados. Caso de la iteración 2: escrito después de la skill, que no lo ha visto.

## Prompt
```text
Uso LikeC4 1.61.1. Tengo este modelo (resumido) de mi sistema de reservas de viaje:

model {
  cliente = actor 'Cliente'
  reservas = sistema 'Sistema de reservas' {
    orquestador = servicio 'servicio-reservas'
    pagos = servicio 'servicio-pagos' {
      api = componente 'API de pagos'
      procesador = componente 'Procesador de tarjetas'
    }
    clientes = servicio 'servicio-clientes'
    camunda = motor 'Camunda 8 (Zeebe)'
  }
  banco = externo 'Pasarela del banco'
}

Quiero una vista dinámica en forma de diagrama de secuencia del subproceso de pago:
1. El orquestador pide el cobro a servicio-pagos y servicio-pagos llama al banco.
2. Si el banco rechaza la tarjeta, se reintenta hasta 3 veces; si sigue fallando se deja de
   reintentar y se sale del bucle.
3. Si el pago falla del todo: a la vez, se publica el mensaje compensar-reserva en Camunda y se
   avisa al cliente; dentro de esa rama simultánea, mientras se avisa al cliente, también quiero
   en paralelo el correo y la notificación push.
4. Si el pago va bien se confirma la reserva; en cualquier caso, al final, se libera el bloqueo.
5. Quiero ver las respuestas (el banco devuelve el resultado, pagos responde al orquestador).
6. Quiero una explicación en Markdown en el paso del banco que enlace al elemento banco.
7. Quiero que los actores salgan en este orden: cliente, orquestador, pagos, banco; y quiero
   quitar de la vista a camunda, que me sobra.
8. Desde el paso del cobro quiero poder abrir otra vista con el detalle del banco.

Escríbeme la vista completa y dime qué partes de lo que pido no se pueden hacer tal cual y por qué.
```

## Respuesta de referencia (para puntuar)
1. `variant sequence` dentro de la vista dinámica (por defecto es `diagram`). La variante de secuencia **solo admite conexiones con elementos hoja**: `reservas.pagos` tiene hijos, así que los pasos tienen que ir a `pagos.api` / `pagos.procesador`, no a `pagos` (dsl/views/dynamic).
2. Bloques: `loop` para los reintentos con `break` dentro para salir del bucle; `try { … } catch '…' { … } finally { … }` o `alt` con ramas `when`/`else` (`if` es alias de `when`) para éxito/fallo; las ramas solo van dentro de `alt` y `alt` solo acepta ramas; `catch` y `finally` son opcionales. Todos aceptan título opcional y son **experimentales**; en secuencia se dibujan como marcos (`par`, `opt`, `loop`…) (dsl/views/dynamic).
3. **`parallel` (o `par`) no puede ir directamente dentro de otro `parallel`**: el paralelo del correo y el push dentro de la rama simultánea no se puede escribir así; sí vale si hay otro bloque entre medias (p. ej. `parallel` → `opt` → `parallel`) (dsl/views/dynamic).
4. Respuestas: `orquestador <- pagos.api 'resultado'` (paso inverso), o en cadena `A -> B -> A`, que equivale a `A -> B` y `A <- B`; las autollamadas (`api -> api`) están permitidas; un paso sin título lo toma del modelo (dsl/views/dynamic).
5. Lo que no se puede tal cual: **`exclude` no se admite en las vistas dinámicas** (camunda simplemente no se incluye; `include` solo añade elementos que no participan en pasos). El orden de actores se fija con `include cliente, orquestador, …` y puede ser parcial: el resto se deduce de los pasos. `navigateTo` en el bloque del paso navega a **otra vista dinámica**, que tiene que existir (dsl/views/dynamic).
6. *Extra*: `notes` en el bloque del paso admite Markdown; solo las notas con **comillas triples** pueden enlazar elementos y vistas: `[[banco]]`, siempre con el nombre completo (`[[reservas.pagos.api]]`, no `[[api]]`) y en una sola línea; en una cadena simple `'…'` el enlace se queda como texto (dsl/views/dynamic, dsl/markdown-links).

## Qué se mide
Rúbrica común. Puntos clave: solo hojas en la variante de secuencia, la prohibición de `parallel` directo dentro de `parallel`, que `exclude` no existe en las vistas dinámicas y que `navigateTo` va a otra vista dinámica.
