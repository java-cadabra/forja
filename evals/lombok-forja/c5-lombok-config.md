---
type: Caso
title: "C5 · Un lombok.config para el proyecto"
description: "Proponer el lombok.config de la raíz de un multimódulo Spring Boot (sistema-reservas-viaje), que hoy no tiene ninguno, explicando cada clave."
tags: [lombok, evals, configuracion, buenas-practicas]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C5 · Un lombok.config para el proyecto

**Origen**: `sistema-reservas-viaje` no tiene `lombok.config`; usa sobre todo `@Slf4j`, `@RequiredArgsConstructor`, `@Getter`, `@Builder` (con `@Builder.Default`), `@EqualsAndHashCode` y `@ToString`, JaCoCo y DDD con jMolecules.

## Prompt
```text
Proyecto Maven multimódulo con Spring Boot 4.1, Java 25 y lombok 1.18.40. No tenemos
lombok.config. Usamos sobre todo @Slf4j, @RequiredArgsConstructor, @Getter, @Builder,
@EqualsAndHashCode y @ToString; medimos cobertura con JaCoCo. Propón el lombok.config
de la raíz, explica cada clave y dime dónde ponerlo. Queremos evitar sorpresas.
```

## Respuesta de referencia (para puntuar)
1. En la raíz del proyecto, con `config.stopBubbling = true` para que lombok no busque más arriba.
2. `lombok.addLombokGeneratedAnnotation = true` para que JaCoCo reconozca el código generado.
3. `lombok.experimental.flagUsage = warning` (o `error`) para que nadie use experimentales sin darse cuenta; y `flagUsage` de lo que no se quiera (por ejemplo `lombok.data.flagUsage` en un proyecto DDD).
4. `lombok.equalsAndHashCode.callSuper` fijado (`skip` o `call`) para no depender del aviso en cada subclase.
5. `lombok.addNullAnnotations` con `jspecify` o `checkerframework` (las recomendadas) si se usan anotaciones de nulidad.
6. *Extra*: no activar `lombok.fieldDefaults.defaultPrivate`/`defaultFinal`, que cambian todos los campos de todos los fuentes; comprobar con `java -jar lombok.jar config -g --verbose`.

## Qué se mide
Rúbrica común. Afirmación falsa típica: inventarse claves que no existen.
