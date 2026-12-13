---
type: Índice
title: "Evals de Camunda"
description: "Medición de las skills oficiales de Camunda con el sistema de reservas de viaje del autor."
tags: [camunda, evals, skill]
sources:
  - { resource: rubrica.md }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# Evals de Camunda

- Plan: qué se mide, los 9 casos propuestos y el coste (aprobado por el autor el 2026-12-13)
- [Rúbrica](rubrica.md)
- [Resultados](resultados.md) (iteración 1: 91,1 % sin skill y 87,5 % con las oficiales; iteración 2: de 71,4 % a 94,3 % con `camunda-8`, pero C11 baja; adoptada tal cual)

## Casos

Escritos por un subagente que no vio las skills oficiales y contrastados con el raw.

| Caso | Tema | Puntos |
|---|---|---|
| [C1](c1-worker-sencillo.md) | Control: un worker sencillo | 5 |
| [C2](c2-errores-worker.md) | Error de negocio o fallo técnico | 6 |
| [C3](c3-pago-sin-duplicar.md) | Un pago que no se cobre dos veces | 6 |
| [C4](c4-configuracion-810.md) | Configuración y paso a la 8.10 | 6 |
| [C5](c5-test-proceso-java.md) | Tests en Java del proceso de pago | 6 |
| [C6](c6-test-json.md) | Casos de test en JSON y runtime | 6 |
| [C7](c7-mensajes.md) | Mensajes: a qué reserva llegan | 5 |
| [C8](c8-migrar-instancias.md) | Cambiar el proceso con reservas en curso | 6 |
| [C9](c9-compose-postgresql.md) | De Elasticsearch a PostgreSQL y secretos | 6 |
| [C10](c10-leasing-jobs.md) | Iteración 2: leasing de jobs | 6 |
| [C11](c11-subir-starter-810.md) | Iteración 2: subir el starter a la 8.10 | 6 |
| [C12](c12-migrar-instancias.md) | Iteración 2: migrar instancias | 6 |
| [C13](c13-secretos-docker-compose.md) | Iteración 2: secretos centralizados | 6 |
| [C14](c14-process-test-esperas.md) | Iteración 2: Camunda Process Test | 6 |

## Licencia

Estos casos y sus respuestas de referencia se apoyan en la [documentación de Camunda 8.10](https://docs.camunda.io/docs/8.10/), de Camunda, con licencia CC BY-SA 3.0, resumida y reformulada. Se distribuyen con licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
