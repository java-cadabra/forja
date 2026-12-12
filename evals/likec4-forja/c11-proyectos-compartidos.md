---
type: Caso
title: "C11 · Un proyecto por equipo con la especificación compartida"
description: "Partir el modelo de sistema-reservas-viaje en un proyecto por equipo que comparten la especificación e importan elementos de otros: configuración, include y exclude, import, nombres de proyecto y nombres ambiguos."
tags: [likec4, evals, configuracion, varios-proyectos]
sources:
  - { resource: https://likec4.dev/config/ }
  - { resource: https://likec4.dev/config/multi-projects/ }
  - { resource: https://likec4.dev/dsl/references/ }
  - { resource: https://likec4.dev/tooling/cli/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C11 · Un proyecto por equipo con la especificación compartida

**Origen**: los seis servicios de `sistema-reservas-viaje` (`servicio-reservas`, `servicio-pagos`, …), repartidos por equipos de forma hipotética. Caso de la iteración 2: escrito después de la skill, que no lo ha visto.

## Prompt
```text
Uso LikeC4 1.61.1. Quiero partir la arquitectura de mi sistema de reservas en un proyecto por
equipo dentro del mismo repositorio:

arquitectura/
  comun/especificacion.c4        <- specification común (tipos, tags, colores)
  reservas/likec4.config.json    <- equipo de reservas
  reservas/modelo.c4
  pagos/likec4.config.json       <- equipo de pagos
  pagos/modelo.c4
  pagos/heredado/likec4.config.json   <- la pasarela antigua, otro proyecto
  pagos/heredado/pasarela.c4
  notas-sueltas.c4               <- un borrador que no es de ningún equipo
  node_modules/...               <- de las herramientas

Mis configuraciones:
reservas/likec4.config.json -> { "name": "reservas@equipo", "include": { "paths": ["/home/dev/arquitectura/comun"] } }
pagos/likec4.config.json    -> { "include": { "paths": ["../comun"] }, "exclude": ["**/borradores/**"] }

pagos/modelo.c4 tiene:
model {
  pagos = servicio 'servicio-pagos' {
    entrada = componente 'Entrada' { api = componente 'API REST' }
    pasarela = componente 'Adaptador' { api = componente 'Cliente REST' }
    procesador = componente 'Procesador' { -> api 'usa' }
  }
}

Desde reservas quiero escribir "orquestador -> pagos.api 'cobra'" y también apuntar
directamente a pasarela.api.

Dime: a qué proyecto pertenece cada archivo, qué está mal en las configuraciones, cómo
referencio desde reservas los elementos de pagos, si hay algún problema con las referencias
dentro de pagos/modelo.c4 y cómo valido y formateo solo un proyecto con la CLI.
```

## Respuesta de referencia (para puntuar)
1. Cada `likec4.config.json` define un proyecto en su carpeta y un archivo pertenece al proyecto con la **carpeta más cercana**: `pagos/heredado/` es su propio proyecto y sus archivos **no** forman parte de `pagos`. `notas-sueltas.c4` y `comun/` (si nadie lo incluye) pertenecen al proyecto **`default`**; al recorrer el espacio de trabajo se saltan `node_modules` y `.git` (config/multi-projects).
2. `name`: único en el espacio de trabajo, no puede ser `default` y **no puede contener `.`, `@` ni `#`** (`reservas@equipo` no vale: letras, dígitos, `_` y `-`). Si se omite (pagos), se usa el nombre de la carpeta, pero el esquema JSON lo marca obligatorio: hay que ponerlo, y es el nombre que usan los demás para importar (config/index).
3. `include.paths` tiene que ser **relativo a la carpeta del proyecto**: no se admiten rutas absolutas, letras de unidad ni URL (`"../comun"`). Se recorre recursivamente (`maxDepth` 3 por defecto, de 1 a 20; `fileThreshold` avisa por encima de 30 archivos). Los patrones `exclude` del proyecto también se aplican a los directorios incluidos, y si se da `exclude` se sustituye el predeterminado `["**/node_modules/**"]`. Se prefiere `include` a los enlaces simbólicos (config/index, config/multi-projects).
4. `import { pagos } from 'pagos'` en el archivo de reservas: **solo se importan elementos de nivel superior del modelo** y el proyecto referenciado tiene que estar cargado en el mismo espacio de trabajo; después se llega a lo anidado desde ese elemento; `pasarela.api` no se puede importar directamente (config/multi-projects).
5. En `pagos` hay dos `api` (en `entrada` y en `pasarela`): dentro de `procesador`, `-> api` falla con *Could not resolve reference to Referenceable named 'api'*, porque un nombre ambiguo no es visible en el ámbito exterior; y `pagos.api` desde reservas también falla, porque `api` es ambiguo en `pagos`. Se arregla con el nombre cualificado (`pagos.entrada.api`, `pasarela.api` o `entrada.api` dentro de pagos): se pueden omitir partes del FQN si sigue siendo único, con el aviso de que eso puede dar errores al refactorizar (dsl/references).
6. *Extra*: `likec4 format --project pagos --check` (`--project` repetible) y `likec4 validate` valida todo el espacio de trabajo: su `--project` solo elige el proyecto cuya **desviación del layout** se valida; para limitar el informe hay `--file` (tooling/cli).

## Qué se mide
Rúbrica común. Puntos clave: la carpeta más cercana y el proyecto `default`, los caracteres prohibidos en `name`, rutas de `include` solo relativas, `import` solo de nivel superior y la referencia ambigua.
