---
type: Resultados
title: "Resultados de las evals de lombok-1"
description: "Notas de los 8 casos sin skill (línea de partida, 2026-11-15) y, más adelante, con skill; puntuación con la rúbrica común y coste por caso."
tags: [lombok, evals, skill]
sources:
  - { resource: rubrica.md }
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# Resultados de las evals de lombok-1

Puntuación con la [rúbrica](rubrica.md). Sin skill: un subagente `general-purpose` (Opus 5.5) por caso, solo con el prompt y sin poder leer archivos (2026-11-15). Puntuó la sesión principal contra la respuesta de referencia de cada caso.

## Línea de partida (sin skill)
| Caso | Puntos de la referencia | Falsas | Código | Nota | Tokens |
|---|---|---|---|---|---:|
| [C1](c1-entidad-jpa.md) entidad JPA | 2+2+2+1 (+1 extra) | 0 | 2 | 100 % | 40.595 |
| [C2](c2-subclase-callsuper.md) callSuper | 2+2+2+2 | 0 | 2 | 100 % | 37.631 |
| [C3](c3-builder-constructor-propio.md) @Builder y constructor propio | 2+2+2+1 | 0 | 2 | 90 % | 37.849 |
| [C4](c4-pom-procesador.md) pom con Java 25 | 2+2+2+0 | 0 | 2 | 80 % | 36.721 |
| [C5](c5-lombok-config.md) lombok.config | 2+2+2+1+1 | 0 | 2 | 83 % | 37.847 |
| [C6](c6-standard-exception.md) @StandardException | 2+2+1+0 | −2 (antes −4) | 2 | 50 % (antes 30 %) | 36.885 |
| [C7](c7-superbuilder-jerarquia.md) @SuperBuilder en una jerarquía | 2+0+1+2+2 (+1 extra) | −2 | 2 | 67 % | 38.432 |
| [C8](c8-jacksonized-dto.md) @Jacksonized con Jackson 3 | 2+0+2+2+2 (+1 extra) | 0 | 2 | 92 % | 38.596 |
| **Media de C3 a C8** (C1 y C2 son de control) | | | | **77,0 %** (antes 73,7 %) | **304.556** (los 8) |

## Qué falló sin skill
- **C6**: dice que basta con que la clase padre tenga `(String)`, cuando la documentación exige también el constructor **sin argumentos** (−2), y fecha `@StandardException` en la 1.18.22, no en la v1.18.21 (−2). No menciona las diferencias de `initCause`. Acierta en que las subclases con mensaje propio no encajan, pero por otro motivo.
- **C4**: no compara `optional` con el `provided` que pide la documentación; no dice que la 1.18.48 es la actual.
- **C5**: deja `callSuper = warn` (el valor por defecto) en vez de fijar `skip` o `call`, y duda de que `jspecify` sea una variante admitida (lo es y es la recomendada). No avisa de `lombok.fieldDefaults.*`.
- **C3**: no menciona el límite de los inicializadores de `@Builder.Default` (no pueden usar `this`).
- **C7**: da `lombok.experimental.SuperBuilder` como el import y dice que sigue siendo experimental, cuando desde la v1.18.48 está en el paquete principal (−2, y el punto 2 a 0); no habla de `lombok.builder.className` en la jerarquía ni nombra las dos clases builder. Acierta en lo demás: toda la jerarquía, sin `@Builder`, `toBuilder` en todas y `@NoArgsConstructor` en la base y en las subclases para JPA.
- **C8**: no dice que `@Jacksonized` es experimental ni desde cuándo existe, ni que solo actúa junto a `@Builder`. Sí conoce `lombok.jacksonized.jacksonVersion += 3` (aunque avisa de que da la clave de memoria) y lo que genera. El caso resultó más fácil de lo previsto.
- **C1 y C2**: completos; añaden incluso riesgos de JPA y DDD que la documentación de lombok no trata.

## Lectura
- El modelo **ya sabe mucho lombok**: 80,5 % sin skill. Lo que le falta es lo **preciso de la documentación**: requisitos exactos (constructores del padre en `@StandardException`), versiones (`desde`, la actual), valores por defecto y variantes recomendadas de `lombok.config`, y la letra pequeña de las experimentales.
- C1 y C2 pasan a ser **casos de control** (decidido por el autor, opción B): no cuentan en la media y solo vigilan que la skill no empeore nada. Se añaden C7 y C8. Con el umbral de la rúbrica (+15 puntos sin bajar ninguno), la media de C3 a C8 tiene que pasar del **73,7 %** al **88,7 %**. La skill tendrá que apuntar a la letra pequeña, las versiones y las claves de configuración, y las tablas «necesitas… → lee…» hacia la wiki.
- Lo mismo se repite en C7: falla en la versión (el paso al paquete principal en la v1.18.48).
- Coste: ≈38.000 tokens por caso, casi todo fijo del subagente `general-purpose`.

**Corrección del 2026-11-15**: en C6 ya no resta fechar `@StandardException` en la 1.18.22: su página dice v1.18.21, pero las notas de versión la ponen en la v1.18.22 (lo vieron los subagentes al escribir las `references/`). C6 pasa del 30 % al 50 % y la media de C3 a C8, del 73,7 % al **77,0 %**; el umbral (+15) queda en el **92,0 %**.

## Con skill (iteración 1, 2026-11-15)
Skill autónoma en inglés (`SKILL.md` y 10 `references/`, ADR-0024), copiada sin `evals/` a una carpeta aparte; un subagente `general-purpose` (Opus 5.5) por caso que solo podía leer la skill y el prompt. Puntuó la sesión principal con la misma rúbrica.

| Caso | Puntos de la referencia | Falsas | Código | Nota | Antes | Tokens |
|---|---|---|---|---|---|---:|
| C1 (control) | 2+2+2+2 (+1 extra) | 0 | 2 | 100 % | 100 % | 46.027 |
| C2 (control) | 2+2+2+2 | 0 | 2 | 100 % | 100 % | 32.444 |
| C3 | 2+2+2+1 (+1 extra) | 0 | 2 | 100 % | 90 % | 33.712 |
| C4 | 2+2+2+2 (+1 extra) | 0 | 2 | 100 % | 80 % | 35.000 |
| C5 | 2+2+2+1+2 (+1 extra) | 0 | 2 | 100 % | 83 % | 51.433 |
| C6 | 2+2+2+1 (+1 extra) | 0 | 2 | 100 % | 50 % | 28.119 |
| C7 | 2+2+2+2+2 (+1 extra) | 0 | 2 | 100 % | 67 % | 40.870 |
| C8 | 2+2+2+2+2 (+1 extra) | 0 | 2 | 100 % | 92 % | 48.322 |
| **Media de C3 a C8** | | | | **100 %** | **77,0 %** | **315.927** (los 8) |

**Veredicto**: +23 puntos sobre C3 a C8 sin bajar ningún caso (los de control se quedan en el 100 %): la skill **pasa** el umbral. Coste: ≈39.500 tokens por caso frente a ≈38.000 sin skill (+4 %): cada subagente leyó `SKILL.md` y una o dos `references/`.

**Qué ha cambiado**: los fallos de la línea de partida desaparecen (import de `@SuperBuilder`, requisito del constructor sin argumentos en `@StandardException`, `provided` frente a `optional` y versión actual, `jacksonVersion` y estado experimental de `@Jacksonized`); todas las respuestas separan lo que dice la documentación de los consejos propios y citan la URL oficial. Los puntos a medias que quedan: C3 dice que el inicializador de `@Builder.Default` pasa a un método estático pero no que no puede usar `this`; C5 deja `callSuper = warn` escrito (lo razona: decidir clase a clase); C6 no explica que una causa null explícita se puede fijar después con `initCause`.

**Límites de esta medición**: 1) la rúbrica tiene techo (el extra compensa los puntos a medias) y ya no discrimina con skill; 2) las `references/` se escribieron después de ver los fallos de la línea de partida, así que hay riesgo de que la skill esté hecha a la medida de estos casos; 3) puntuó la misma sesión que escribió la skill. Para la siguiente iteración: casos nuevos que la skill no haya visto y un evaluador independiente a ciegas.

## Con skill (iteración 2, 2026-11-15): casos nuevos y evaluador a ciegas
Tres casos escritos después de la skill, que ella no había visto ([C9](c9-value-build-propio.md), [C10](c10-singular-agregado.md), [C11](c11-qualifier-requiredargs.md)), con código real de `sistema-reservas-viaje`. Por caso, un subagente `general-purpose` (Opus 5.5) sin skill y otro con la skill copiada sin `evals/`; un script barajó las dos respuestas en A y B y guardó la clave aparte; un **evaluador independiente** (otro subagente) puntuó A y B con la rúbrica, sin saber cuál llevaba skill, comprobando las afirmaciones en `docs/1/` y la wiki. La clave se abrió al terminar los tres. Notas con el tope del 100 % (como en la iteración 1; el evaluador dio 108 % y 110 % por los extra).

| Caso | Sin skill | Con skill | Diferencia | Tokens sin | Tokens con | Tokens evaluador |
|---|---|---|---|---:|---:|---:|
| C9 `@Value` y `build()` propio | 75 % | 100 % (108 %) | +25 | 43.166 | 69.789 | 58.029 |
| C10 `@Singular` en el agregado | 92 % | 92 % | 0 | 42.375 | 54.482 | 68.604 |
| C11 `@Qualifier` y `@RequiredArgsConstructor` | 100 % (110 %) | 100 % (110 %) | 0 (el evaluador prefiere la de skill) | 40.793 | 57.741 | 54.024 |
| **Media** | **89,0 %** | **97,3 %** | **+8,3** | 126.334 | 182.012 | 180.657 |

**Veredicto**: la skill **no baja ningún caso** y mejora claramente donde está la letra pequeña (C9: omisión sin aviso del `build()` propio, restricción de la clase builder, constructor de paquete que gana al de `@Value`, `@FieldDefaults` experimental), pero la media sube **+8,3 puntos**, por debajo del umbral de +15. En C10 y C11 el modelo sin skill ya respondía casi perfecto: los casos resultaron fáciles. Coste con skill: +44 % de tokens por caso (lee `SKILL.md` y una o dos `references/`).

**Lo que dicen los evaluadores**: con skill, las respuestas se ciñen más a la documentación (recomendación oficial de `lombok.singular.auto = false`, `onConstructor_` como «apaño» que puede desaparecer, aviso si ya existe el campo del logger) y separan lo que es de Spring o consejo propio. Sin skill, en C10 avisa de algo práctico que la de skill solo deja en el código: al quitar `@Builder.Default`, el `@NoArgsConstructor` deja la lista a `null`.

**Lectura**: el umbral de +15 se fijó con casos elegidos donde el modelo fallaba; con casos nuevos al azar, buena parte del lombok corriente ya lo sabe y el margen solo aparece en la letra pequeña. Junto con la iteración 1 (+23 en C3 a C8), la skill mejora de forma medible sin empeorar nada; no hay ningún fallo de la skill que corregir en `references/`. Límites: tres casos, un solo evaluador por caso y la rúbrica sigue teniendo techo. Las respuestas, las evaluaciones y la clave quedaron en el scratchpad de la sesión (no se guardan en el repositorio).
