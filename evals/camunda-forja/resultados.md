---
type: Resultados
title: "Resultados de las evals de Camunda"
description: "Iteración 1: las skills oficiales de Camunda no mejoran la media (91,1 % sin skill, 87,5 % con ellas) y bajan dos casos. Iteración 2: con la propia corta camunda-8, de 71,4 % a 94,3 % en cinco casos nuevos, pero uno baja."
tags: [camunda, evals, skill]
sources:
  - { resource: rubrica.md }
  - { url: "https://github.com/camunda/skills/tree/95b1455b6bbfb13768270a721218f8350d43cba0", version: "1.0.0" }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# Resultados de las evals de Camunda

## Iteración 1 (2026-12-13): sin skill frente a las oficiales

Un subagente `general-purpose` (Opus 5.5) respondió los 9 casos sin skill y sin consultar nada; otro, con las seis skills oficiales del plan delante (commit `95b1455b`, sin sus `evals/`) y sin web. Un tercero puntuó las parejas barajadas en A y B con la [rúbrica](rubrica.md), comprobando en `docs/8/` y el raw. La clave se abrió al terminar y las notas se calcularon con código. Todo en iteracion-1/.

| Caso | Sin skill | Con las oficiales | Diferencia |
|---|---:|---:|---:|
| [C1](c1-worker-sencillo.md) worker sencillo (control) | 100 % | 83 % | −17 |
| [C2](c2-errores-worker.md) error de negocio o fallo técnico | 100 % | 100 % | 0 |
| [C3](c3-pago-sin-duplicar.md) pago sin duplicar | 86 % | 86 % | 0 |
| [C4](c4-configuracion-810.md) configuración y paso a la 8.10 | 86 % | 71 % | −15 |
| [C5](c5-test-proceso-java.md) tests en Java | 93 % | 93 % | 0 |
| [C6](c6-test-json.md) tests en JSON | 100 % | 86 % | −14 |
| [C7](c7-mensajes.md) mensajes | 100 % | 100 % | 0 |
| [C8](c8-migrar-instancias.md) migrar instancias | 71 % | 71 % | 0 |
| [C9](c9-compose-postgresql.md) PostgreSQL y secretos | 93 % | 93 % | 0 |
| **Media de C2 a C9** | **91,1 %** | **87,5 %** | **−3,6** |

**Veredicto**: las oficiales no mejoran la media y bajan dos casos (C4 y C6), además del de control. Según la rúbrica, no se adoptan tal cual y se debate con el autor una skill propia. **Decidido el mismo día** (ADR-0035): una skill propia corta, camunda-8, solo con los huecos, medida en la iteración 2.

## Lectura
- **Una bajada la causa la skill**: `camunda-job-workers` dice que el starter «is bundled with and requires Spring Boot 4.0.x». Era así antes; en la 8.10 es la 4.1.x (`apis-tools/camunda-spring-boot-starter/getting-started.md`). La respuesta lo repite en C1 y en C4, y en los dos casos es toda la diferencia.
- **La otra puede ser azar**: en C6 la respuesta con las oficiales inventa dos propiedades del runtime remoto (lo avisa como duda) y no comprueba el orden. Las skills no tratan ese runtime ni dicen nada equivocado sobre él.
- **No tratan lo nuevo de la 8.10**: ni el business ID, ni el almacenamiento en RDBMS, ni los secretos centralizados, ni la migración de instancias, ni el leasing de jobs (en ellas *lease* es solo el tiempo del job). Su texto habla de «8.8+» y de la 8.9.
- **El modelo ya sabe casi todo**: 91,1 % sin skill, frente al 47,3 % de LikeC4. Una skill propia solo puede ganar unos 9 puntos en estos casos.

## Lo que fallan las dos
| Caso | Hueco |
|---|---|
| C3 | el leasing de jobs: `with-lease`, `INVALID_STATE` y que es permanente para el job |
| C4 | las propiedades `camunda.client.zeebe.*` siguen funcionando con aviso; Spring Boot 4.1.x incluido; el `ObjectMapper` de la 8.10.12 |
| C5 | `hasNotActivatedElements` no espera |
| C8 | hay que mapear el flujo ya recorrido hasta el gateway y los eventos de mensaje con el mismo nombre |
| C9 | la configuración de los secretos centralizados, su caché de 20 minutos y `SECRET_RESOLUTION_ERROR` |

Solo C8 queda por debajo del 80 % sin skill (71 %).

## Coste
| Paso | Según el aviso del subagente | Según `consumo.py --subagentes` |
|---|---:|---:|
| Sin skill | 74.518 | 148.626 |
| Con las oficiales | 158.242 | 307.744 |
| Evaluador | 236.845 | 246.612 |
| **Total** | **469.605** | **702.982** |

La estimación era de 430.000-560.000: se cumple con la primera medida y se pasa con la segunda, que es la que pide la rúbrica (suma la entrada, la escritura en caché y la salida de todos los mensajes).

## Límites
- Una sola pasada por configuración y un solo evaluador: 3,6 puntos son cuatro puntos de rúbrica repartidos en dos casos. Se puede afirmar que no ayudan en estos casos, no que empeoren en general.
- Los casos preguntan por lo que el autor usa y por la letra pequeña de la 8.10. No miden aquello para lo que más sirven las oficiales: escribir y validar BPMN, manejar `c8ctl`, FEEL, DMN, formularios o conectores.
- Lo equivocado que la respuesta declara como duda no cuenta como falso; solo quita puntos en su apartado.
- Corregida después la referencia de [C7](c7-mensajes.md), punto 2: el business ID se puede asignar una vez a una instancia en marcha que no lo tenga. No cambia ninguna nota.

## Iteración 2 (2026-12-13): sin skill frente a camunda-8

Cinco casos nuevos (C10 a C14), uno por tema de camunda-8 (publicable como `camunda-forja`), escritos por un subagente que no vio la skill, los casos anteriores ni lo que había fallado. Otro respondió sin nada, otro con `camunda-8` y un tercero puntuó a ciegas las parejas barajadas. La skill no se tocó entre medias. Todo en iteracion-2/.

| Caso | Sin skill | Con camunda-8 | Diferencia |
|---|---:|---:|---:|
| [C10](c10-leasing-jobs.md) leasing de jobs | 71 % | 100 % | +29 |
| [C11](c11-subir-starter-810.md) subir el starter a la 8.10 | 93 % | 86 % | −7 |
| [C12](c12-migrar-instancias.md) migrar instancias | 64 % | 100 % | +36 |
| [C13](c13-secretos-docker-compose.md) secretos centralizados | 43 % | 100 % | +57 |
| [C14](c14-process-test-esperas.md) Camunda Process Test | 86 % | 86 % | 0 |
| **Media** | **71,4 %** | **94,3 %** | **+22,9** |

**Veredicto**: supera el 90 % de media, pero **no cumple la otra condición** del ADR-0035, que ningún caso baje: C11 pierde un 7 %. **Adoptada tal cual por el autor** el mismo día, con esa bajada como excepción.

### Lectura
- **Sube mucho donde la skill tiene una `reference`**: leasing, migración y secretos llegan al 100 %. Sin skill, la respuesta inventa la propiedad del lease, olvida el flujo ya recorrido en el plan de migración y no conoce la carpeta `secrets/`.
- **C11 baja por un hueco de la skill**: no dice que `camunda-spring-boot-3-starter` necesita Micrometer 1.16 o superior (Spring Boot 3.5 trae la 1.15). La respuesta con la skill pone antes otra causa y no da la versión. En lo que la skill sí cubre (propiedades heredadas y fechas) gana a la otra. Es un solo intento: no se sabe si la bajada se repetiría.
- **C14 empata**: la skill solo lleva un dato de Process Test. Las dos fallan en lo mismo: qué pasa si la acción de un `when().then()` no cambia el estado, y que Process Test no admite `CommandLineRunner`.

### Coste
Según `consumo.py --subagentes`: redactor 266.900, sin skill 56.093, con skill 73.196 y evaluador 195.113. Total, **591.302** (estimado, 450.000-650.000).

### Límites
- Una sola pasada por configuración y un solo evaluador.
- Los casos tratan los temas para los que se escribió la skill: la mejora no dice nada de otros temas de Camunda.
- En las parejas se cambió una URL de la documentación por «la documentación oficial», porque delataba qué respuesta llevaba la skill.
