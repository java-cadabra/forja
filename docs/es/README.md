# forja

**Skills para agentes sobre frameworks y bibliotecas, forjadas a partir de su documentación oficial y medidas antes de publicarse.**

[Read in English](../../README.md) · Esta versión es solo para leer: las skills se instalan desde `skills/`, en inglés.

Los agentes de código ya conocen lo básico de los frameworks populares. Donde se equivocan es en la letra pequeña: una opción que solo existe en una orden, un valor por defecto que cambió hace dos versiones, una propiedad que la documentación dice que se ignora, un límite que nadie recuerda. Cada skill de este repositorio va a por esa letra pequeña, para una versión fija del framework, y cada dato que contiene se ha comprobado en la documentación oficial de esa versión.

## Skills

| Skill | Para | Incluye la skill oficial | Evals a ciegas |
|---|---|---|---|
| [`likec4-forja`](../../skills/likec4-forja/) | [LikeC4](https://likec4.dev) 1.61.1 (arquitectura como código) | sí: `likec4-dsl` de `likec4/likec4` en `v1.61.1`, más una capa comprobada | solo la oficial 36,8 % → con la capa de forja 100 % ([resultados](../../evals/likec4-forja/resultados.md)) |
| [`archunit-forja`](../../skills/archunit-forja/) | [ArchUnit](https://www.archunit.org) 1.5.x (actual 1.5.1), tests de arquitectura en Java | no hay skill oficial: forjada desde cero | sin skill 81,6 % → con la skill 93,0 % en casos que no había visto ([resultados](../../evals/archunit-forja/resultados.md)) |
| [`lombok-forja`](../../skills/lombok-forja/) | [Project Lombok](https://projectlombok.org) 1.18.x (actual 1.18.48) | no hay skill oficial: forjada desde cero | sin skill 89,0 % → con la skill 97,3 % en casos que no había visto ([resultados](../../evals/lombok-forja/resultados.md)) |
| [`camunda-forja`](../../skills/camunda-forja/) | [Camunda](https://docs.camunda.io/docs/8.10/) 8.10: leasing de jobs, paso del starter, migración de instancias y secretos centralizados | no: se midieron las oficiales y no ayudaban (91,1 % sin ellas, 87,5 % con ellas) | sin skill 71,4 % → con la skill 94,3 % en casos que no había visto, **con un caso peor** (93 % → 86 %) ([resultados](../../evals/camunda-forja/resultados.md)) |

Cada carpeta de skill es autónoma: `SKILL.md`, `references/`, `LICENSE` y `NOTICE.md`.

## Instalación

Con la [CLI de skills](https://skills.sh) (Claude Code, Cursor, Codex y otros agentes):

```sh
npx skills add java-cadabra/forja --list                    # ver qué hay
npx skills add java-cadabra/forja --skill likec4-forja      # instalar una skill en el proyecto actual
npx skills add java-cadabra/forja --skill lombok-forja -g   # o para tu usuario
```

O copia la carpeta a mano; por ejemplo, `skills/likec4-forja/` a `.claude/skills/likec4-forja/` en tu proyecto. El nombre de la carpeta tiene que seguir siendo el `name` de `SKILL.md`.

Para fijar una versión, usa las etiquetas (ver [Versiones](#versiones)): `git clone --depth 1 --branch likec4-forja@1.61.1-1 https://github.com/java-cadabra/forja` y copia la skill desde ahí.

## Cómo se hace una skill

Cada skill sale de un taller privado que sigue las mismas cuatro fases con cada framework. Casi todos los pasos son scripts deterministas; los modelos de lenguaje solo hacen lo que necesita criterio (traducir, redactar, evaluar), y cada uno de esos pasos lo comprueba un script o un revisor independiente.

```mermaid
flowchart LR
  A["Documentación oficial<br/>de una versión<br/>(raw, con hashes, inmutable)"] --> B["Traducción íntegra<br/>(fidelidad comprobada<br/>por script)"]
  B --> C["Wiki de conceptos<br/>(cada uno con su fuente<br/>y versión)"]
  C --> D["Skill<br/>(SKILL.md + references/)"]
  D --> E{"¿Pasa las<br/>evals a ciegas?"}
  E -- no --> D
  E -- sí --> F["Se publica aquí<br/>como &lt;tema&gt;-forja"]
```

1. **Raw**: la documentación oficial de una versión se descarga tal cual, con un manifiesto de URL, commits y hashes SHA-256. Nada de lo descargado se ejecuta nunca.
2. **Docs**: cada página se traduce entera (el autor lee en español), y un script comprueba que no se ha perdido ni cambiado ningún encabezado, bloque de código, tabla o imagen.
3. **Wiki**: los conceptos, cada uno enlazado a su página de origen y su versión. Las capas y las skills cortas que solo cubren huecos medidos (`camunda-forja`) se saltan este paso y salen directamente del raw.
4. **Skill**: `SKILL.md` dice cómo trabajar y cuándo leer cada referencia; `references/` guarda la letra pequeña, y cada sección termina con su URL oficial. Las skills se escriben en inglés, el idioma que mejor leen los agentes.

## Primero, la skill oficial

Cada vez más proyectos publican su propia skill. La regla aquí es medirla antes de escribir nada:

```mermaid
flowchart TD
  S["Tema nuevo"] --> Q{"¿El proyecto publica<br/>una skill oficial?"}
  Q -- no --> N["Forjar una skill desde cero<br/>(lombok-forja)"]
  Q -- sí --> M["Medirla con evals a ciegas"]
  M --> R{"¿≥ 90 % y ningún caso<br/>peor que sin ella?"}
  R -- sí --> U["Usar la oficial tal cual<br/>(aquí no se publica nada)"]
  R -- no --> L["Escribir una capa solo para los temas<br/>en los que falla, comprobada en la documentación"]
  L --> C["Skill combinada: la oficial, sin tocar,<br/>+ la capa (likec4-forja)"]
  M -. "mala, abandonada o<br/>con licencia incompatible" .-> N
```

Una excepción hasta ahora: las skills oficiales de Camunda no mejoraban las respuestas, así que `camunda-forja` es una skill propia corta, solo con los temas en los que fallaba el modelo. Se aceptó aunque uno de sus cinco casos saca menos que sin ella; los [resultados](../../evals/camunda-forja/resultados.md) explican por qué.

Solo cuentan las skills oficiales: las que publica la organización del propio framework para sus usuarios. Las de la comunidad y las pensadas para quienes contribuyen al proyecto no cuentan.

## Anatomía de una skill combinada

Una skill combinada la **genera un script; nunca se edita a mano**. La skill oficial se copia sin cambios desde una etiqueta fija; solo se sustituye su frontmatter. La capa de forja va al final, y sus referencias viven en su propia carpeta para que los nombres no choquen.

```text
skills/likec4-forja/
├── SKILL.md              ← nuestro frontmatter (name, description, license, versión)
│                            + el cuerpo del SKILL.md oficial, sin cambios
│                            + sección «Forja layer»: reglas, datos que se suelen equivocar,
│                              correcciones al texto oficial, qué referencia leer
├── references/           ← referencias oficiales, sin cambios
│   └── forja/            ← referencias de la capa (cada dato con su URL oficial)
├── LICENSE               ← MIT (la capa de forja)
└── NOTICE.md             ← licencias de la skill oficial y de la documentación, con el commit usado
```

Cuando la capa y el texto oficial no coinciden, manda la capa, y dice por qué: cada corrección cita lo que dice de verdad la documentación de esa versión. Cuando la skill oficial saca una versión nueva, el generador la vuelve a descargar, rehace la skill y se repiten las evals.

## Cómo se miden las skills

Cada skill tiene sus propios casos, escritos a partir de proyectos reales: las preguntas que de verdad hace un desarrollador. El método:

```mermaid
flowchart LR
  W["Quien escribe los casos<br/>(no ha visto la skill)"] --> P["Prompts +<br/>respuestas de referencia"]
  P --> X["Respuesta A<br/>(línea de partida)"]
  P --> Y["Respuesta B<br/>(con la skill)"]
  X --> Z["Parejas barajadas,<br/>clave aparte"]
  Y --> Z
  Z --> V["Evaluador a ciegas<br/>comprueba cada afirmación<br/>en la documentación"]
  V --> T["Nota por caso"]
```

- **Casos escritos a ciegas**: desde la segunda iteración, los casos los escribe un agente que no ha visto la skill, para que la skill no se pueda hacer a la medida de ellos.
- **Respuestas independientes**: una sin la skill (o solo con la oficial) y otra con ella. Cada una solo puede leer su propia carpeta de skill.
- **Evaluador a ciegas**: recibe las dos respuestas como A y B en orden aleatorio, comprueba cada afirmación dudosa en la documentación traducida y en la original, y puntúa con una [rúbrica](../../evals/likec4-forja/rubrica.md): 2 puntos por punto de la referencia, −2 por afirmación falsa, hasta 2 puntos por código que funciona, +1 por extras útiles, con un tope del 100 %.
- **Qué se publica**: los casos (con sus prompts y respuestas de referencia), la rúbrica y los resultados, tal como se midieron. Las respuestas en bruto, no. Los casos están en español porque en español se midieron.

## Versiones

Una skill va ligada a una versión de su framework. Su versión es `<versión del framework>-<revisión>`, y cada versión publicada es una etiqueta de git:

```text
likec4-forja@1.61.1-1     LikeC4 1.61.1, primera revisión de la skill
likec4-forja@1.61.1-2     la misma versión de LikeC4, skill mejorada
likec4-forja@1.62.0-1     la siguiente versión de LikeC4
```

La versión está también en el frontmatter de cada `SKILL.md` (`metadata.forja-version`, `metadata.framework-version` y, en las combinadas, `metadata.official-skill`). Fija la etiqueta que corresponda a la versión que usas.

## Estructura del repositorio

```text
skills/<nombre>/      una carpeta por skill, lista para instalar
evals/<nombre>/       casos, rúbrica y resultados de cada skill (en español)
docs/es/              este README en español
tools/check.py        la comprobación que se ejecuta en cada push (GitHub Actions)
CHANGELOG.md          una entrada por etiqueta publicada
LICENSE               MIT (camunda-forja tiene la suya: CC BY-SA 4.0)
```

## Licencias

- El texto escrito para forja (capas, skills forjadas y esta documentación) tiene [licencia MIT](../../LICENSE), salvo `camunda-forja`.
- **`camunda-forja` y sus evals tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)**, porque adaptan la documentación de Camunda, que es CC BY-SA 3.0. Si compartes una versión modificada, tiene que mantener una licencia compatible del mismo tipo.
- Las skills oficiales y los fragmentos de documentación conservan sus licencias. El `NOTICE.md` de cada skill las nombra, con el commit exacto usado. LikeC4 y su skill `likec4-dsl` son MIT (© Denis Davydkov); la documentación de Lombok es MIT (© The Project Lombok Authors); la guía de usuario de ArchUnit es Apache-2.0 (© TNG Technology Consulting GmbH).
- forja no tiene relación con LikeC4, Project Lombok, ArchUnit, Camunda ni ningún otro proyecto cuyas skills o documentación usa.
