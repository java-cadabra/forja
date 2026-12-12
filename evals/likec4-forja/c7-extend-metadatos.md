---
type: Caso
title: "C7 · extend de elementos y relaciones y la fusión de metadatos"
description: "servicio-pagos enriquecido desde un archivo de operaciones con extend: cómo se fusionan las claves de metadatos repetidas, cómo se identifica la relación que se extiende y qué cambia con extend dentro de un diff."
tags: [likec4, evals, extend, metadata, diff]
sources:
  - { resource: https://likec4.dev/dsl/extend/ }
  - { resource: https://likec4.dev/dsl/model/ }
  - { resource: https://likec4.dev/dsl/diff/ }
  - { resource: https://likec4.dev/tooling/model-api/reference/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C7 · extend de elementos y relaciones y la fusión de metadatos

**Origen**: `docs/doc_arquitectura.md` de `sistema-reservas-viaje` (servicio de pagos y sus workers) y `docs/doc_deployment.md` (datos de operación que llevaría un equipo de plataforma).

## Prompt
```text
Uso LikeC4 1.61.1. En model.c4 tengo:

specification {
  element microservicio
  element sistema
  element componente
  relationship grpc
  tag critica
}
model {
  camunda = sistema 'Camunda 8' {
    zeebe = componente 'Zeebe'
  }
  reservas = microservicio 'servicio-reservas'
  pagos = microservicio 'servicio-pagos' {
    metadata {
      version '1.2.0'
      equipo 'pagos'
      tareas ['procesar-pago', 'confirmar-reserva']
    }
  }
  reservas -[grpc]-> camunda.zeebe 'despliega procesos'
}

El equipo de plataforma mantiene aparte operaciones.c4:

model {
  extend pagos {
    metadata {
      version '1.3.0'
      equipo 'pagos'
      tareas ['confirmar-reserva', 'marcar-reserva-advertencia']
      critico true
    }
  }
  extend reservas -> camunda.zeebe 'despliega procesos' {
    #critica
    link https://grafana.local/d/zeebe 'Latencia'
  }
}

Preguntas:
1. ¿Qué metadatos tiene pagos al final? ¿version se sobrescribe con 1.3.0?
2. ¿El extend de la relación está bien? ¿A qué relación se aplica?
3. Quiero añadir el mismo enlace de Grafana a la relación entre las instancias de
   reservas y zeebe en el modelo de despliegue: ¿cómo?
4. Para la versión 2 de pagos he empezado un diff rfc-pagos-v2 con
   add { extend pagos { metadata { version '2.0.0' } } } y querría meter también ahí el
   extend de la relación. ¿Qué pasará con version al aplicarlo?
5. En un script con la API del modelo, ¿qué tipo me devuelve getMetadata('version') y
   getMetadata('critico')?
```

## Respuesta de referencia (para puntuar)
1. Con `extend` en el bloque `model`, las claves repetidas **se fusionan en arrays**, no se sobrescriben: `version: ['1.2.0', '1.3.0']`; los valores repetidos se eliminan y, si queda uno solo, se guarda como cadena (`equipo: 'pagos'`); los arrays se fusionan sin duplicados (`tareas: ['procesar-pago', 'confirmar-reserva', 'marcar-reserva-advertencia']`); `critico` es una clave nueva (dsl/extend.md).
2. Una relación se identifica por origen, destino, dirección, **tipo** y título: `extend reservas -> camunda.zeebe 'despliega procesos'` busca una relación **sin tipo**, que no es la del modelo; hay que escribir `extend reservas -[grpc]-> camunda.zeebe 'despliega procesos' { … }`. Una relación sin título y una con `""` son la misma para `extend` (dsl/extend.md).
3. No se puede: por ahora `extend` de relaciones solo funciona en el modelo lógico, no en las relaciones del modelo de despliegue (dsl/extend.md).
4. Un `extend` dentro de un diff **sobrescribe** las claves de metadatos: al aplicarlo, `version` queda en `'2.0.0'` (los tags y enlaces se añaden si faltan, los hijos y relaciones van al final del elemento). Un diff **no puede extender relaciones**: hay que quitar la relación en `remove` y añadir una nueva en `add` (dsl/diff.md, dsl/extend.md).
5. `getMetadata(clave)` devuelve `string | string[] | undefined` (comprobar con `Array.isArray`): `version` es un array; los booleanos se guardan como cadena, así que `critico` vale `'true'` (tooling/model-api/reference.md).
6. *Extra*: dentro de un mismo bloque `metadata`, una clave repetida reúne todos sus valores en un array en el orden en que se definieron; al mostrarse, las claves salen en orden alfabético (dsl/model.md).

## Qué se mide
Rúbrica común. Puntos clave: fusión en arrays con eliminación de duplicados y vuelta a cadena, que el tipo forma parte de la identidad de la relación y la diferencia con `extend` dentro de un diff.
