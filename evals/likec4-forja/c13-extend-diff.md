---
type: Caso
title: "C13 · Un diff que añade fidelización y retira las notificaciones por correo"
description: "Un diff de LikeC4 sobre sistema-reservas-viaje que añade un servicio de fidelización, extiende un elemento y una relación y borra otro: validación, metadatos al aplicar (extend en diff frente a extend en model), comentarios, vistas y solapamientos."
tags: [likec4, evals, diff, extend]
sources:
  - { resource: https://likec4.dev/dsl/diff/ }
  - { resource: https://likec4.dev/dsl/extend/ }
  - { resource: https://likec4.dev/tooling/cli/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C13 · Un diff que añade fidelización y retira las notificaciones por correo

**Origen**: los servicios `servicio-clientes`, `servicio-reservas` y `servicio-pagos` de `sistema-reservas-viaje`, con un cambio previsto hipotético (programa de fidelización). Caso de la iteración 2: escrito después de la skill, que no lo ha visto.

## Prompt
```text
Uso LikeC4 1.61.1. Modelo actual (resumido):

model {
  reservas = sistema 'Reservas' {
    orquestador = servicio 'servicio-reservas'
    clientes = servicio 'servicio-clientes' {
      metadata { owner 'equipo-clientes'  sla '99.5' }
    }
    pagos = servicio 'servicio-pagos'
    correo = servicio 'Notificaciones por correo'
  }
  reservas.orquestador -> reservas.pagos 'cobra' { metadata { timeout '5s' } }
  reservas.orquestador -> reservas.correo 'avisa'
}
views {
  view correo of reservas.correo { include * }
  dynamic view reserva { reservas.orquestador -> reservas.pagos 'cobra'
                         reservas.orquestador -> reservas.correo 'avisa' }
}

Propuesta del equipo (va en propuestas/fidelizacion.c4):

// Aprobado en el comité del 3 de diciembre
diff fidelizacion 'RFC-7: Programa de puntos' {
  description 'Puntos por cada reserva pagada'
  remove {
    reservas.correo
  }
  add {
    extend reservas {
      // lo mantiene el equipo de clientes
      fidelizacion = servicio 'servicio-fidelizacion'
    }
    extend reservas.clientes {
      #fidelizacion
      metadata { owner 'equipo-crm' }
    }
    extend reservas.orquestador -> reservas.pagos 'cobra' {
      metadata { timeout '10s' }
    }
    reservas.pagos -> reservas.fidelizacion 'suma puntos'
  }
  views {
    dynamic view reserva { reservas.pagos -> reservas.fidelizacion 'suma puntos' }
  }
}

Otro equipo tiene en paralelo un diff "crm" que también hace extend de reservas.clientes con
metadata { owner 'equipo-ventas' }.

Preguntas: ¿es válido este diff?, corrígelo si hace falta. Si lo aplico, ¿cómo queda
exactamente el modelo (metadatos de clientes, dónde van el servicio y la relación nuevos, qué
pasa con la vista correo, con el paso de la vista reserva y con mis comentarios)? ¿Sería
distinto si pusiera esos mismos extend en un bloque model? ¿Cómo lo aplico desde la CLI
viendo antes el resultado, y qué pasa con el diff "crm"?
```

## Respuesta de referencia (para puntuar)
1. Errores de validación: un diff **no puede extender relaciones** (hay que quitar `reservas.orquestador -> reservas.pagos 'cobra'` en `remove` y añadirla de nuevo con sus metadatos; en `remove` una relación se identifica por origen, destino, tipo, título y dirección); y la vista dinámica del diff **tiene que usar un id que no esté en uso** (`reserva` ya existe). Además, lo que se quita tiene que existir y lo que se añade no debe existir (dsl/diff).
2. Metadatos: el `extend` **dentro de un diff sobrescribe** las claves al aplicar (`owner 'equipo-crm'`, `sla '99.5'` se queda); tags y enlaces se añaden si faltan; hijos y relaciones van al final del cuerpo del elemento. Con `extend` en un bloque `model` las claves repetidas se **fusionan en arrays** sin duplicados (`owner: ['equipo-clientes', 'equipo-crm']`) (dsl/diff, dsl/extend).
3. Aplicar: quita `reservas.correo` con todo lo que lo referencia (borrado seguro: sus relaciones, referencias en predicados…) y **también la vista `correo` (limitada al elemento quitado) y el paso de la vista dinámica `reserva` con ese elemento**; fusiona `add` (`fidelizacion` va dentro de la definición de `reservas`), una relación va al bloque `model` que define el **elemento raíz de su origen**, mueve las vistas dinámicas a un bloque `views` y borra el diff (dsl/diff).
4. Comentarios: se borran el título, la descripción y los comentarios del diff, **y también las líneas de comentario justo encima del diff** (`// Aprobado…` se pierde); solo se mueven con el elemento añadido los comentarios **dentro de sus llaves**; `// lo mantiene…` está dentro de `extend reservas { }` pero encima de `fidelizacion`, fuera de sus llaves, así que también se pierde (en el ejemplo de la página, `// Owned by the payments team` desaparece y solo queda el comentario de dentro de `payments`). Para conservar el porqué: en una `description` del modelo o en el mensaje del commit (dsl/diff).
5. Solapamiento: los dos diffs dan **valores distintos a la misma clave de metadatos** del mismo elemento → se solapan; se notifica como aviso en los dos y nunca se resuelve solo. CLI: `likec4 diff apply fidelizacion --dry-run` (cambios por archivo y solapamientos, sin escribir) y después `likec4 diff apply fidelizacion --accept-overlaps` cuando los responsables se pongan de acuerdo. Los demás diffs nunca se cambian: si `crm` se rompe, el resultado lo nombra; la orden termina con **1** si el diff no existe, se rechaza o quedan errores (dsl/diff, tooling/cli).
6. *Extra*: hasta aplicarlo, el modelo se queda «as is»; un build estático incluye los diffs de sus fuentes (para publicar sin él, excluir su archivo en la configuración); las vistas de comparación ofrecen **As-is**, **Changes** y **To-be** con el mismo layout (dsl/diff).

## Qué se mide
Rúbrica común. Puntos clave: que el diff no puede extender relaciones ni reutilizar un id de vista, que su `extend` sobrescribe metadatos (frente a la fusión en `model`), lo que se lleva el apply (vista `of`, pasos y comentarios) y el solapamiento con `--accept-overlaps`.
