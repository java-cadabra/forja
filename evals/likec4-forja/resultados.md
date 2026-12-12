---
type: Resultados
title: "Resultados de las evals de LikeC4"
description: "Iteración 1: la skill oficial likec4-dsl sube de 47 % a 69 % (cinco temas por debajo del 80 %). Iteración 2: con la complementaria likec4-1, de 36,8 % a 100 % en cinco casos nuevos a ciegas."
tags: [likec4, evals, skill]
sources:
  - { resource: rubrica.md }
  - { url: "https://github.com/likec4/likec4/tree/v1.61.1/skills/likec4-dsl", version: "1.61.1" }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# Resultados de las evals de LikeC4

## Iteración 1 (2026-12-12): sin skill frente a la oficial

Decisión C del autor (2026-12-11): medir la skill oficial antes de decidir. Casos escritos por un subagente que solo leyó la traducción, el raw y `sistema-reservas-viaje`; un subagente `general-purpose` (Opus 5.5) respondió los 8 sin skill y sin leer archivos, y otro con la skill oficial `likec4-dsl` de la etiqueta `v1.61.1` (sin `evals/`); un evaluador independiente puntuó las parejas barajadas en A y B con la [rúbrica](rubrica.md), comprobando en `docs/1/` y el raw. La clave se abrió al terminar. Todo en iteracion-1/.

| Caso | Sin skill | Con la oficial | Diferencia |
|---|---:|---:|---:|
| [C1](c1-modelo-servicios.md) modelo (control) | 83 % | 92 % | +9 |
| [C2](c2-saga-vista-dinamica.md) saga como vista dinámica | 0 % (−17 %) | 42 % | +42 |
| [C3](c3-despliegue-compose.md) despliegue | 67 % | 75 % | +8 |
| [C4](c4-varios-archivos.md) varios archivos y proyectos | 67 % | 67 % | 0 |
| [C5](c5-predicados-vistas.md) predicados | 58 % | 92 % | +34 |
| [C6](c6-cli-ci.md) CLI en CI | 42 % | 75 % | +33 |
| [C7](c7-extend-metadatos.md) `extend` y metadatos | 33 % | 33 % | 0 |
| [C8](c8-model-api-script.md) API del modelo | 64 % | 100 % | +36 |
| **Media de C2 a C8** | **47,3 %** | **69,1 %** | **+21,9** |

**Coste**: redactar los casos 153.998 tokens; sin skill 43.645 (los 8); con skill 99.537 (los 8, leyó `SKILL.md` y varias `references/`); evaluador 164.799. Total ≈462.000 (estimado 250.000-300.000).

## Lectura
- **La oficial ayuda mucho**: +21,9 puntos de media y no baja ningún caso. Donde más: la API del modelo (C8, sin skill inventa `logger: 'vite'` y olvida un `await`), los predicados (C5, el significado exacto de `.**`), la CLI (C6, sin skill inventa `validate --strict`) y las vistas dinámicas (C2, sin skill niega que exista `alt`).
- **Pero no llega**: 69 % de media, lejos del 90 % de la regla, y cinco casos por debajo del 80 %. Lo que ni con ella se sabe: que la secuencia solo admite elementos hoja y que las vistas dinámicas no admiten `exclude` (C2); que `group` existe en las vistas de despliegue y `includeAncestors` (C3); la referencia ambigua entre archivos e `import` solo de nivel superior (C4); `--max-warnings 0` y la GitHub Action (C6, a medias); la fusión de metadatos, `extend` en un diff (sobrescribe) y que `extend` de relaciones no vale en despliegue (C7).
- **Una afirmación de la oficial no se puede comprobar**: dice que el ámbito no cruza archivos y que entre archivos hay que usar siempre el FQN; la documentación solo dice que los elementos «suben» mientras sean únicos, sin hablar de archivos. El evaluador lo restó en las dos respuestas de C4 (no cambia la diferencia).

## Límites
- Los casos buscan letra pequeña a propósito: las notas absolutas son bajas en las dos configuraciones.
- Un solo evaluador y una sola pasada por configuración; C1 de control sale al 83-92 % porque su referencia pide explicar las reglas de los nombres.

## Iteración 2 (2026-12-12): la oficial sola frente a la oficial más likec4-1

Con la decisión B (ADR-0033) se forjó la complementaria `likec4-1` (`SKILL.md` y 5 `references/` desde el raw 1.61.1). Cinco casos nuevos ([C9](c9-vista-dinamica-pago.md) a [C13](c13-extend-diff.md)), escritos por un subagente que no vio ninguna de las dos skills ni los casos anteriores, sobre los cinco temas flojos. Un subagente respondió con la oficial sola y otro con las dos juntas; evaluador independiente a ciegas, como en la iteración 1. Todo en iteracion-2/.

| Caso | Solo la oficial | Oficial + likec4-1 | Diferencia |
|---|---:|---:|---:|
| C9 pago como vista de secuencia | 25 % | 100 % | +75 |
| C10 despliegue en dos entornos | 25 % | 100 % | +75 |
| C11 proyectos con la especificación compartida | 67 % | 100 % | +33 |
| C12 pipeline que valida y publica en Pages | 42 % | 100 % | +58 |
| C13 diff con extend y metadatos | 25 % | 100 % | +75 |
| **Media** | **36,8 %** | **100 %** | **+63,2** |

**Coste**: redactar los casos 114.624 tokens; solo la oficial 100.495; las dos 90.728 (leer las dos skills no costó más: acertó antes); evaluador 128.549. Total ≈434.000.

**Veredicto**: con la complementaria la media pasa del 36,8 % al 100 % y no baja ningún caso: **pasa** la regla del ADR-0033. Lo que falla con la oficial sola son justo sus afirmaciones sin respaldo o los huecos que `likec4-1` corrige: `exclude` en vistas dinámicas, pasos a elementos con hijos en la variante de secuencia y orden de los actores (C9); `group` en despliegue y estilos compartidos (C10); comentarios en el JSON de configuración, que se lee como JSON5 (C11); `likec4/actions@v1` y `--base ./` (C12); `extend` en un diff que sobrescribe y lo que se lleva el *apply* (C13).

**Límites**: los casos tratan los cinco temas para los que se escribió la complementaria (es lo que se quería medir, pero el 100 % no dice nada de otros temas, donde manda la oficial); un solo evaluador; la oficial sola saca aquí menos que en la iteración 1 (36,8 % frente a 69,1 %) porque los casos son de letra pequeña en sus puntos flojos. El evaluador creyó ver un error en el punto 4 de C13 (comentarios dentro del elemento añadido); entonces se descartó, pero en la iteración 3 se vio que tenía razón: `// lo mantiene…` está fuera de las llaves de `fidelizacion` y se pierde. Se corrigió la referencia; no afectó a ninguna nota.

## Iteración 3 (2026-12-12): la combinada `likec4-forja` frente a la oficial más likec4-1 por separado

Con el ADR-0034, la oficial y la capa se publican como una sola skill, `likec4-forja`, que genera `herramientas/forja.py` (oficial v1.61.1 sin tocar más `capa.md` y `references/forja/`). Para comprobar que no pierde nada al unirse, un subagente respondió C9 a C13 con la combinada y un evaluador a ciegas la comparó con las respuestas de «oficial + likec4-1» de la iteración 2 (parejas barajadas; clave aparte). Todo en iteracion-3/.

| Caso | Oficial + likec4-1 (por separado) | likec4-forja (combinada) |
|---|---:|---:|
| C9 pago como vista de secuencia | 100 % | 100 % |
| C10 despliegue en dos entornos | 100 % | 100 % |
| C11 proyectos con la especificación compartida | 100 % | 100 % |
| C12 pipeline que valida y publica en Pages | 100 % | 100 % |
| C13 diff con extend y metadatos | 100 % | 100 % |
| **Media** | **100 %** | **100 %** |

**Coste** (según `consumo.py`): respuestas con la combinada 134.836 tokens; evaluador 131.367; un primer intento de respuestas que se paró sin terminar, 85.364. Total ≈351.000.

**Veredicto**: la combinada rinde igual que las dos skills por separado; ninguna afirmación falsa en ninguna de las dos. Diferencias menores: en C9 una aplana el `parallel` anidado y la otra usa `parallel → opt → parallel` (las dos válidas); en C10 una usa `style … where tag is #critico` en lugar de `element.tag = #critico` (1 de 2 en código, compensado por el extra).

**Corrección**: el evaluador señaló, con razón, que el punto 4 de C13 estaba mal en la referencia (ver la iteración 2); se corrigió [C13](c13-extend-diff.md). Las dos respuestas ya lo decían bien.
