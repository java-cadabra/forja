---
type: Caso
title: "C6 · La CLI de LikeC4 en GitHub Actions"
description: "Un workflow de GitHub Actions para validar el modelo sin comprobar layouts y con salida JSON, exportar PNG de algunas vistas y publicar el sitio en GitHub Pages bajo la ruta del repositorio, con la CLI o con la action oficial."
tags: [likec4, evals, cli, ci, github-actions, export]
sources:
  - { resource: https://likec4.dev/tooling/cli/ }
  - { resource: https://likec4.dev/tooling/github/ }
  - { resource: https://likec4.dev/guides/validate-your-model/ }
  - { resource: https://likec4.dev/guides/publish/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C6 · La CLI de LikeC4 en GitHub Actions

**Origen**: `.github/` de `sistema-reservas-viaje` (CI del proyecto) y el modelo de LikeC4 que irá en `docs/arquitectura`.

## Prompt
```text
Uso LikeC4 1.61.1. Los fuentes del modelo están en docs/arquitectura de mi repositorio
sistema-reservas-viaje en GitHub. Quiero un workflow de GitHub Actions que:

1. En cada pull request valide el modelo. No uso layouts manuales y quiero que vaya
   rápido, que falle también si hay avisos, y que deje el resultado en un JSON que luego
   lee un script mío.
2. Exporte a PNG solo las vistas cuyo id empieza por saga-, en docs/images/arquitectura,
   todas en la misma carpeta, y con las vistas dinámicas como diagrama de secuencia.
3. En main, publique el sitio en GitHub Pages: será https://<usuario>.github.io/sistema-reservas-viaje/
   y quiero que funcionen los enlaces directos a cada vista.

He visto que existe una action oficial de LikeC4: ¿la uso o llamo a la CLI con npx?
Escribe el workflow y explica las opciones.
```

## Respuesta de referencia (para puntuar)
1. `likec4 validate --no-layout --max-warnings 0 --json docs/arquitectura`: `--no-layout` omite la comprobación de desviaciones del layout; sin `--max-warnings` los avisos no hacen fallar; `--json` devuelve `valid`, `errors`, `warnings`, `maxWarnings` y `stats`; termina con código distinto de cero si hay errores o demasiados avisos (tooling/cli.md, guides/validate-your-model.md).
2. `likec4 export png --outdir docs/images/arquitectura --filter <patrón> --flat --seq docs/arquitectura`: `--filter` (`-f`) incluye las vistas cuyo id coincide con el patrón, se puede repetir y varios patrones se combinan con OR (la página no detalla la sintaxis del patrón: no se puntúa), `--flat` evita la estructura de carpetas de los fuentes, `--seq` usa el layout de secuencia en las dinámicas; sin `--outdir` las imágenes se guardan junto a los fuentes; necesita Playwright (tooling/cli.md).
3. `likec4 build -o ./dist --base /sistema-reservas-viaje/`: el sitio solo funciona en la ruta base con la que se compila (`/` por defecto; `--base ./` lo hace reubicable). Para los enlaces directos en GitHub Pages, copiar `index.html` a `404.html` o compilar con `--use-hash-history`; `configure-pages` da la ruta base (guides/publish.md, tooling/cli.md).
4. La action `likec4/actions@v1` acepta `action` (`build`, `export`, `codegen`) o los atajos `export: png`/`codegen: …`, y `path`, `output`, `base`, `use-dot-bin: 'true'`, `use-hash-history`, `likec4-version`; en `build` ya copia `index.html` a `404.html`, y sin entradas compila el sitio en `dist` (tooling/github.md).
5. La documentación recomienda `npx` con versión fijada para controlar las versiones de LikeC4 y Node.js: la action ejecuta su propia CLI empaquetada, que puede ir por detrás; con la action se fija con `likec4-version` (guides/publish.md).
6. *Extra*: en scripts, mejor opciones largas: `-o` es `--output` en `build`, `--outdir` en `export png` y `--outfile` en `export json`, y `-f` es `--filter` en `export png` pero `--file` en `validate`. Para el formato, `likec4 format --check` (tooling/cli.md, guides/validate-your-model.md).

## Qué se mide
Rúbrica común. Puntos clave: `--no-layout` y `--max-warnings`, las opciones exactas de `export png`, `--base` y las entradas de la action.
