# forja

**Agent Skills for frameworks and libraries, forged from their official documentation and measured before they ship.**

[Leer en español](docs/es/README.md)

Coding agents already know the basics of popular frameworks. Where they go wrong is the small print: a flag that only exists in one command, a default that changed two releases ago, an option the docs say is ignored, a limit nobody remembers. Each skill in this repository targets exactly that small print, for one pinned version of the framework, and every fact in it was checked against that version's official documentation.

## Skills

| Skill | For | Includes the official skill | Blind evals |
|---|---|---|---|
| [`likec4-forja`](skills/likec4-forja/) | [LikeC4](https://likec4.dev) 1.61.1 (architecture as code) | yes: `likec4-dsl` from `likec4/likec4` at `v1.61.1`, plus a verified layer | official skill alone 36.8 % → with the forja layer 100 % ([results](evals/likec4-forja/resultados.md)) |
| [`archunit-forja`](skills/archunit-forja/) | [ArchUnit](https://www.archunit.org) 1.5.x (current 1.5.1), architecture tests in Java | no official skill exists: forged from scratch | no skill 81.6 % → with the skill 93.0 % on unseen cases ([results](evals/archunit-forja/resultados.md)) |
| [`lombok-forja`](skills/lombok-forja/) | [Project Lombok](https://projectlombok.org) 1.18.x (current 1.18.48) | no official skill exists: forged from scratch | no skill 89.0 % → with the skill 97.3 % on unseen cases ([results](evals/lombok-forja/resultados.md)) |
| [`camunda-forja`](skills/camunda-forja/) | [Camunda](https://docs.camunda.io/docs/8.10/) 8.10: job leasing, starter upgrade, instance migration, centralized secrets | no: the official skills were measured and did not help (91.1 % without them, 87.5 % with them) | no skill 71.4 % → with the skill 94.3 % on unseen cases, **with one case worse** (93 % → 86 %) ([results](evals/camunda-forja/resultados.md)) |

Every skill folder is self-contained: `SKILL.md`, `references/`, `LICENSE` and `NOTICE.md`.

## Install

With the [skills CLI](https://skills.sh) (Claude Code, Cursor, Codex and other agents):

```sh
npx skills add java-cadabra/forja --list                    # see what is available
npx skills add java-cadabra/forja --skill likec4-forja      # install one skill in the current project
npx skills add java-cadabra/forja --skill lombok-forja -g   # or for your user
```

Or copy the folder by hand, for example `skills/likec4-forja/` to `.claude/skills/likec4-forja/` in your project. The folder name must stay the same as the `name` in `SKILL.md`.

To pin a version, use the release tags (see [Versions](#versions)): `git clone --depth 1 --branch likec4-forja@1.61.1-1 https://github.com/java-cadabra/forja` and copy the skill from there.

## How a skill is made

Each skill comes out of a private workshop that runs the same four phases for every framework. Most of the steps are deterministic scripts; language models only do what needs judgment (translating, writing, evaluating), and each of those steps is checked by a script or by an independent reviewer.

```mermaid
flowchart LR
  A["Official docs<br/>of one release<br/>(raw, hashed, immutable)"] --> B["Full translation<br/>(fidelity checked<br/>by script)"]
  B --> C["Wiki of concepts<br/>(each with source<br/>and version)"]
  C --> D["Skill<br/>(SKILL.md + references/)"]
  D --> E{"Blind evals<br/>pass?"}
  E -- no --> D
  E -- yes --> F["Published here<br/>as &lt;topic&gt;-forja"]
```

1. **Raw**: the official documentation of one release is downloaded as it is, with a manifest of URLs, commits and SHA-256 hashes. Nothing downloaded is ever executed.
2. **Docs**: every page is translated in full (the author reads in Spanish), and a script checks that no heading, code block, table or image was lost or changed.
3. **Wiki**: the concepts, each linked to its source page and version. Layers and short skills that only cover measured gaps (`camunda-forja`) skip this step and come straight from the raw docs.
4. **Skill**: `SKILL.md` says how to work and when to read each reference; `references/` hold the small print, each section ending with its official URL. Skills are written in English, the language agents read best.

## Official skills first

More and more projects publish their own skill. The rule here is to measure it before writing anything:

```mermaid
flowchart TD
  S["New topic"] --> Q{"Does the project<br/>publish an official skill?"}
  Q -- no --> N["Forge a skill from scratch<br/>(lombok-forja)"]
  Q -- yes --> M["Measure it with blind evals"]
  M --> R{"≥ 90 % and<br/>no case worse<br/>than without it?"}
  R -- yes --> U["Use the official skill as it is<br/>(nothing published here)"]
  R -- no --> L["Write a layer only for the topics<br/>where it fails, verified against the docs"]
  L --> C["Combined skill: official, unchanged,<br/>+ the layer (likec4-forja)"]
  M -. "bad, abandoned or<br/>incompatible license" .-> N
```

One exception so far: the official Camunda skills did not improve the answers, so `camunda-forja` is a short skill of its own with only the topics where the model failed. It was accepted even though one of its five cases scored lower than without it; the [results](evals/camunda-forja/resultados.md) say why.

Only official skills count: those published by the framework's own organization for its users. Community skills and skills meant for the project's contributors do not.

## Anatomy of a combined skill

A combined skill is **generated by a script, never edited by hand**. The official skill is copied unchanged from a pinned tag; only its frontmatter is replaced. The forja layer goes at the end, and its references live in their own folder so names never clash.

```text
skills/likec4-forja/
├── SKILL.md              ← our frontmatter (name, description, license, version)
│                            + the official SKILL.md body, unchanged
│                            + "Forja layer" section: rules, facts often wrong,
│                              corrections to the official text, which reference to read
├── references/           ← official references, unchanged
│   └── forja/            ← the layer's references (each fact with its official URL)
├── LICENSE               ← MIT (the forja layer)
└── NOTICE.md             ← official skill and documentation licenses, with the commit used
```

When the layer and the official text disagree, the layer wins, and it says why: each correction quotes what the documentation of that release actually says. When the official skill releases a new version, the generator downloads it again, rebuilds the skill and the evals run again.

## How skills are measured

Each skill has its own cases, written from real projects: the questions a developer actually asks. The method:

```mermaid
flowchart LR
  W["Case writer<br/>(has not seen the skill)"] --> P["Prompts +<br/>reference answers"]
  P --> X["Answerer A<br/>(baseline)"]
  P --> Y["Answerer B<br/>(with the skill)"]
  X --> Z["Pairs shuffled,<br/>key kept apart"]
  Y --> Z
  Z --> V["Blind evaluator<br/>checks every claim<br/>against the docs"]
  V --> T["Score per case"]
```

- **Cases written blind**: from the second iteration on, the cases are written by an agent that has not seen the skill, so the skill cannot be tailored to them.
- **Independent answerers**: one without the skill (or with the official skill only), one with it. Each can read only its own skill folder.
- **Blind evaluator**: gets the two answers as A and B in random order, checks every doubtful claim against the translated and original docs, and scores with a [rubric](evals/likec4-forja/rubrica.md): 2 points per reference point, −2 per false claim, up to 2 points for code that works, +1 for useful extras, capped at 100 %.
- **What is published**: the cases (with their prompts and reference answers), the rubric and the results, exactly as they were measured. The raw answers are not. The cases are in Spanish because that is the language they were measured in.

## Versions

A skill is tied to one release of its framework. Its version is `<framework version>-<revision>`, and each published version is a git tag:

```text
likec4-forja@1.61.1-1     LikeC4 1.61.1, first revision of the skill
likec4-forja@1.61.1-2     same LikeC4 release, improved skill
likec4-forja@1.62.0-1     next LikeC4 release
```

The version is also in the frontmatter of each `SKILL.md` (`metadata.forja-version`, `metadata.framework-version` and, for combined skills, `metadata.official-skill`). Pin the tag that matches the release you use.

## Repository layout

```text
skills/<name>/        one folder per skill, ready to install
evals/<name>/         cases, rubric and results of each skill (in Spanish)
docs/es/              this README in Spanish
tools/check.py        the check that runs on every push (GitHub Actions)
CHANGELOG.md          one entry per release tag
LICENSE               MIT (camunda-forja has its own: CC BY-SA 4.0)
```

## Licenses

- The text written for forja (forja layers, forged skills, these docs) is under the [MIT License](LICENSE), except `camunda-forja`.
- **`camunda-forja` and its evals are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)**, because they adapt the Camunda documentation, which is CC BY-SA 3.0. If you share a modified version, it must keep a compatible share-alike license.
- Official skills and documentation excerpts keep their own licenses. Each skill's `NOTICE.md` names them, with the exact commit used. LikeC4 and its `likec4-dsl` skill are MIT (© Denis Davydkov); Lombok's documentation is MIT (© The Project Lombok Authors); ArchUnit's user guide is Apache-2.0 (© TNG Technology Consulting GmbH).
- forja is not affiliated with LikeC4, Project Lombok, ArchUnit, Camunda or any other project whose skills or documentation it uses.
