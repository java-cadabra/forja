---
type: Caso
title: "C8 · Un script con la API del modelo y el modelo tipado"
description: "Script de Node.js en TypeScript que carga el espacio de trabajo con LikeC4.fromWorkspace, falla si el modelo no es válido y lista las relaciones entrantes y salientes de servicio-reservas; y cuándo usar el modelo tipado de likec4 gen model."
tags: [likec4, evals, model-api, codegen, typescript]
sources:
  - { resource: https://likec4.dev/tooling/model-api/ }
  - { resource: https://likec4.dev/tooling/model-api/reference/ }
  - { resource: https://likec4.dev/tooling/code-generation/model/ }
  - { resource: https://likec4.dev/tooling/cli/ }
  - { resource: https://likec4.dev/guides/validate-your-model/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C8 · Un script con la API del modelo y el modelo tipado

**Origen**: `docs/doc_arquitectura.md` de `sistema-reservas-viaje` (servicio-reservas como orquestador, con componentes internos) y `scripts/` del proyecto.

## Prompt
```text
Uso LikeC4 1.61.1. Los fuentes están en docs/arquitectura y hay dos proyectos (dos
likec4.config.json): reservas-viaje y camunda-plataforma. En reservas-viaje, reservas es
un microservicio con hijos api, worker y repo.

Quiero un script de Node.js en TypeScript que:
1. cargue el modelo de reservas-viaje y termine con error si el modelo no es válido;
2. liste las relaciones entrantes y salientes de reservas, separando las que tocan al
   propio elemento de las que tocan a sus componentes, con origen, destino y título;
3. libere los recursos al terminar.

Además quiero un modelo con tipos para usarlo en tests de Vitest (que falle la compilación
si escribo mal un id) y en una página web. ¿Cómo lo genero, dónde lo deja y qué exporta?
¿Cuándo uso eso y cuándo cargar el espacio de trabajo como en el script?
```

## Respuesta de referencia (para puntuar)
1. `import { LikeC4 } from 'likec4'` y `await LikeC4.fromWorkspace('docs/arquitectura', { throwIfInvalid: true })` (por defecto `throwIfInvalid` es `false` y `printErrors` es `true`; también `logger`, `logLevel` y `graphviz: 'wasm' | 'binary'`), o comprobar `likec4.hasErrors()` / `getErrors()` (tooling/model-api/index.md).
2. Con varios proyectos, `await likec4.computedModel('reservas-viaje')` (`likec4.projects()` lista los ids); `computedModel()` basta para recorrer, `layoutedModel()` añade el layout. Liberar con `await likec4.dispose()` o con `await using` (tooling/model-api/index.md).
3. `model.element('reservas')` (lanza si no existe; `findElement` devuelve `null`) y `incoming(filtro)` / `outgoing(filtro)`: devuelven las relaciones del elemento **y de sus descendientes**, y el filtro (`'all' | 'direct' | 'to-descendants'` en las entrantes, `'all' | 'direct' | 'from-descendants'` en las salientes) separa las del propio elemento de las de sus componentes. `incomers()` / `outgoers()` dan los elementos (tooling/model-api/reference.md).
4. Los métodos devuelven **iteradores**: `.filter()`, `.map()`, `.toArray()` o expandirlos; de cada relación se usan `source` y `target` (elementos), `isTagged()` y `getMetadata()` (tooling/model-api/index.md, tooling/model-api/reference.md).
5. `likec4 gen model --outfile ./test/likec4-model.ts docs/arquitectura --project reservas-viaje` (alias `gen ts`; el archivo debe terminar en `.ts`, `.mts` o `.cts`; por defecto `likec4-model.ts` en el espacio de trabajo, o en la carpeta del proyecto si hay varios). Exporta `likec4model` y los tipos `$ElementId`, `$ViewId`, `$DeploymentId`, `$ElementKind`, `$Tag`, `$MetadataKey`, `$Aux`…; importa de `likec4/model`, así que hace falta `likec4` en las dependencias (tooling/code-generation/model.md).
6. El modelo tipado es una **instantánea** analizada en el build (volver a generarlo tras cambiar los fuentes, p. ej. en `prebuild` o en el global setup de Vitest), funciona en Node y en el navegador y tiene ids tipados; `fromWorkspace` analiza en cada ejecución, solo en Node, con ids como cadenas. No usar `--skip-layout` si se dibujan vistas (tooling/code-generation/model.md, guides/validate-your-model.md).

## Qué se mide
Rúbrica común. Puntos clave: `throwIfInvalid`, el proyecto en `computedModel`, los filtros de `incoming`/`outgoing` y la diferencia entre el modelo tipado y `fromWorkspace`.
