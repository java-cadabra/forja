---
type: Caso
title: "C12 · Pipeline que valida en cada PR y publica en GitHub Pages"
description: "Workflow de GitHub Actions para el modelo LikeC4 de sistema-reservas-viaje: formato, validación con avisos y deriva del layout en cada PR, y publicación del sitio en GitHub Pages bajo la subruta del repositorio, con la CLI o con likec4/actions."
tags: [likec4, evals, cli, ci, github-actions, publicar]
sources:
  - { resource: https://likec4.dev/tooling/cli/ }
  - { resource: https://likec4.dev/tooling/github/ }
  - { resource: https://likec4.dev/guides/publish/ }
  - { resource: https://likec4.dev/guides/validate-your-model/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C12 · Pipeline que valida en cada PR y publica en GitHub Pages

**Origen**: el repositorio `sistema-reservas-viaje` (con `.github/`), publicado como sitio de proyecto en GitHub Pages de forma hipotética. Caso de la iteración 2: escrito después de la skill, que no lo ha visto.

## Prompt
```text
Uso LikeC4 1.61.1. Mi modelo está en arquitectura/ del repositorio sistema-reservas-viaje,
con dos proyectos (reservas y pagos) y layouts manuales guardados. Quiero un workflow de
GitHub Actions así:

En cada pull request:
- que falle si algún .c4 no está formateado, pero sin reescribir nada;
- que falle con errores y también con cualquier aviso;
- que compruebe la deriva del layout manual solo del proyecto reservas (el de pagos aún no
  tiene layouts fiables);
- que deje un JSON con el resultado de la validación como artefacto.
  Un compañero me dice que use "-f" para filtrar por proyecto.

En cada push a main:
- publicar el sitio en https://<usuario>.github.io/sistema-reservas-viaje/ ; quiero usar
  likec4/actions@v1 porque me parece más simple que npx, y que los enlaces "Share" a una
  vista funcionen al abrirlos directamente.

Escríbeme el workflow completo, dime con qué códigos de salida termina cada orden, qué pasa si
me olvido de la ruta base, y cómo pruebo en local que el build funciona antes de publicarlo.
```

## Respuesta de referencia (para puntuar)
1. `likec4 validate --max-warnings 0`: termina con **0** si el modelo es válido y con **1** si hay errores o más avisos de los permitidos; **sin `--max-warnings` los avisos no hacen fallar**. Comprueba sintaxis, semántica y desviación del layout (`--no-layout` la omite). `--project/-p` en `validate` solo elige el proyecto cuya **desviación del layout** se valida. `-f` en `validate` es **`--file`** (solo informa de esos archivos), no un filtro de proyectos: `-f` cambia de significado según la orden (`--filter` en `export png/jpg`). `--json` da `valid`, `errors`, `warnings`, `maxWarnings` y `stats` (tooling/cli, guides/validate-your-model).
2. `likec4 format --check` no escribe nada y termina con **1** si algún archivo necesita formato (`--project` repetible o `--files` para limitar) (tooling/cli, guides/validate-your-model).
3. Ruta base: el sitio solo funciona en la base para la que se compiló (`/` por defecto); sin `--base /sistema-reservas-viaje/` la página sale **en blanco** porque pide los recursos a `/assets/...`. En el workflow de Pages se toma de `actions/configure-pages` (`--base "${{ steps.pages.outputs.base_path }}/"`, vacío con dominio propio). `--base ./` da un sitio reubicable (guides/publish, tooling/cli).
4. `likec4/actions@v1` con `action: build`, `path: arquitectura`, `output`, `base`: copia `index.html` a `404.html` (GitHub Pages no tiene fallback de SPA y los enlaces a vistas darían 404; la alternativa es `use-hash-history: 'true'`). Ejecuta **su propia CLI empaquetada, que puede ir por detrás**: fijar con la entrada `likec4-version`. Las entradas booleanas van como cadena `'true'`; todas son opcionales y por defecto compila en `dist`. Para Pages: **Settings → Pages → Source: GitHub Actions**, permisos `pages: write` e `id-token: write`, `upload-pages-artifact` y `deploy-pages` (tooling/github, guides/publish).
5. En local: `likec4 build -o ./dist --base /sistema-reservas-viaje/` y `likec4 preview -o ./dist` con **el mismo `--base`**; `preview` sirve lo compilado, no las fuentes, y **siempre responde a las rutas desconocidas con `index.html`**, así que no demuestra que el servidor tenga fallback de SPA. Con npx, Node.js **22.23.3 o posterior** y versión fijada (`likec4@x.y.z` o `npm ci` con el lockfile) (guides/publish, tooling/cli).
6. *Extra*: `--output-single-file` genera un solo HTML que siempre navega por hash; `-o` es `--output` en `build` pero `--outdir` en las exportaciones (tooling/cli, guides/publish).

## Qué se mide
Rúbrica común. Puntos clave: los códigos de salida y que los avisos no fallan sin `--max-warnings`, el significado de `-f` y de `--project` en `validate`, la página en blanco sin `--base`, el `404.html` y la versión empaquetada de la action.
