# Multi-file models and projects (LikeC4 1.61.1)

Small print for splitting a model across files and projects: merging, scope, hoisting, ambiguity, FQNs, `extend`, project discovery, `import`, `include`/`exclude`, symlinks. It also marks what the 1.61.1 docs do NOT say, so you do not present guesses as documented rules; see "Corrections to likec4-dsl" at the end.

## Source files and merging

- Extensions: the DSL intro says `.likec4` or `.c4`; the project-config page lists `.c4`, `.likec4`, `.like-c4`.
- All sources of a project are merged into a single model. You are free to organize folders as you like; the folder layout carries no meaning for the model.
- A file must contain at least one top-level statement. The intro lists `specification`, `model`, `views`, `global`, `diff` (`import` is documented on the multi-projects page).
- The same block type may repeat in one file (`views { }` twice). Each `views` block can carry its own "local styles" that apply only to views in that block.

Source: https://likec4.dev/dsl/intro/ (LikeC4 1.61.1)

## Scope, hoisting and ambiguous names

- "Lexical scope with hoisting, almost like in JavaScript." Every element body `{...}` creates a new scope; inside it `it` and `this` are the element itself.
- An element is hoisted in its scope and also *bubbles* to the upper scopes **as long as it stays unique**. So you may reference an element declared later in the file.
- An ambiguous name is **not visible** in the outer scope. The failure is reported as an unresolved reference, not as "ambiguous":

```likec4
model {
  service service1 {
    component api
    component frontend
    frontend -> api      // ✅ service1.api
    frontend -> graphql  // ✅ unique in the model, declared below
  }
  frontend -> api // ⛔️ Could not resolve reference to Referenceable named 'api'.
  service service2 {
    component api
    component graphql
    frontend -> api      // ✅ service2.api ('frontend' is unique in model)
  }
}
```

- The same text `frontend -> api` resolves to different elements depending on the enclosing scope. Fix ambiguity by moving the relationship into a scope where the name is unique, or by qualifying it.
- Adding a second element with the same name **anywhere** in the model can break short references that used to resolve (they stop bubbling).

Source: https://likec4.dev/dsl/references/ (LikeC4 1.61.1)

## Fully qualified and partially qualified names

- Top-level elements (directly in `model`) are available globally. Use FQNs (`service1.api`) for nested elements; FQNs also work from inside a nested body (`-> service2.api` from `service1.frontend`).
- Parts of an FQN may be **omitted** if the result stays unique:

```likec4
model {
  service service {
    component backend1 { component api }
    component backend2 { component api
                         component graphql }
  }
  frontend -> service.backend1.api // ✅ full FQN
  frontend -> backend1.api         // ✅ backend1 unique in model, api unique in backend1
  frontend -> service.api          // ⛔️ Could not resolve ... 'api' is ambiguous in 'service'
  frontend -> service.graphql      // ✅ backend2 omitted, graphql unique in service
}
```

- Docs caution: omitting parts "may be error-prone when you refactor the model". In multi-file models prefer full FQNs: any file can add a same-named element and break a shortened path.

Source: https://likec4.dev/dsl/references/ (LikeC4 1.61.1)

## References across files: documented vs. not documented

What the docs say:
- All files are merged into one model; top-level elements are global (so a top-level `customer` from `landscape.c4` is usable by bare name from any file of the project).
- Inside `extend X { }`, the body inherits the scope of the target X. The docs' own example resolves a short name declared in **another file**:

```likec4
// cloud/service1.c4
model { extend cloud { service1 = service 'Service 1' } }
// cloud/service2.c4
model {
  extend cloud {
    service2 = service 'Some Service 2'
    service2 -> service1 // ✅ service1 is known inside 'cloud'
  }
}
```

- The target of `extend` must be written as an FQN (see next section).

What the docs do NOT say:
- Nothing states that scope or hoisting is per file, or that short names are "file-scoped".
- Nothing states explicitly whether a nested element declared in file A bubbles up to the `model` scope of file B (e.g. bare `rds` for `amazon.rds` from another file). It is not documented either way: use the FQN (`amazon.rds`), which is always safe.
- No documented "unused/duplicate across files" rule beyond FQN uniqueness per model.

Sources: https://likec4.dev/dsl/extend/ and https://likec4.dev/dsl/references/ (LikeC4 1.61.1)

## extend: adding children and properties from another file

- `extend` enriches an existing element and lets you define **nested elements** (and relationships between them) in a separate file. It can also add tags, `metadata` and `link`.
- The extended element must be referenced by its **FQN**; a bare nested name fails even if unique:

```likec4
model {
  extend service2       // ⛔️ Error: service2 not found in the global scope
  extend cloud.service2 // ✅ Resolved by fully qualified name
}
```

- The same element may be extended many times across files. Metadata merging (model `extend`): duplicate keys from original and extensions merge into arrays; values are de-duplicated; if one unique value remains it is stored as a string; arrays from both sides are merged and de-duplicated. An `extend` inside a `diff` **overrides** metadata keys instead of merging.
- Relationship extension: identity is source + target + direction (`->` vs `<->`) + kind (if specified) + title (if specified). `extend frontend -> api "Makes requests"` targets the **untyped** relation; `frontend -[sync]-> api "Makes requests"` is a different relation. No title and `""` are the same (both normalized to empty), so `extend a -> b` matches `a -> b` and `a -> b ""`.
- Extending relationships works only for the **logical model**; deployment-model relationships cannot be extended.

Source: https://likec4.dev/dsl/extend/ (LikeC4 1.61.1)

## Projects: config files, discovery, nesting, default project

- The config file is **optional**. Without any, all source files of the workspace form one project named `default` with default settings.
- Recognized names: `likec4.config.json`, `.likec4.config.json`, `.likec4rc` (parsed as **JSON5**: comments and trailing commas allowed) and `likec4.config.{ts,mts,cts,js,mjs,cjs}` (loaded directly, no build step; `likec4/config` is provided, install `likec4` only for editor type checking). Use **one config file per folder**.
- Discovery: LikeC4 scans the workspace (the folder open in the editor, or the path given to the CLI) for config files, skipping folders like `node_modules` and `.git`. Each config defines a project in its folder (folder + subfolders).
- A source file belongs to the project with the **closest** folder. Files outside any project folder **and not included by any project** belong to `default`.
- Projects can be **nested**: files of the nested project are not part of the parent project.

```text
cloud/likec4.config.json
cloud/service1.c4               -> project of cloud/
cloud/nested/likec4.config.json
cloud/nested/service3.c4        -> 'nested' project, not 'cloud'
```

Sources: https://likec4.dev/config/ and https://likec4.dev/config/multi-projects/ (LikeC4 1.61.1)

## Project name rules

- `name` identifies the project; other projects use it in `import ... from '<name>'`.
- Must be **unique in the workspace**; cannot be `default` (reserved for files outside any project); cannot contain `.`, `@` or `#` (use letters, digits, `_`, `-`).
- If omitted, LikeC4 uses the **folder name**. The JSON schema still marks `name` as required, so set it explicitly.
- Project `title` (shown in the project selector and browser tab) is different from the app config `title` (application title, `'LikeC4'` by default).

Sources: https://likec4.dev/config/ and https://likec4.dev/config/files/ (LikeC4 1.61.1)

## import between projects

```likec4
import { serviceA } from 'projectA'   // 'projectA' = project name, not a path

model {
  serviceB = service {
    -> serviceA.api 'calls serviceA'  // nested element reached through the imported top-level one
  }
}
```

Documented limitations ("at the moment"):
- Referenced projects must be **loaded in the same workspace**.
- Only **top-level model elements** can be imported (not nested elements, not specification, views, deployment nodes).

Not documented: aliasing (`as`), wildcard imports, whether an `import` is visible beyond the file that declares it, or importing specification kinds. To share specification, use `include` (below), not `import`.

Source: https://likec4.dev/config/multi-projects/ (LikeC4 1.61.1)

## include: sharing sources from outside the project folder

```json
{
  "$schema": "https://likec4.dev/schemas/config.json",
  "name": "cloud",
  "include": { "paths": ["../shared"], "maxDepth": 5, "fileThreshold": 50 }
}
```

- `paths` (required): directories, **relative to the project folder** (the folder containing the config). Absolute paths (`/usr/share`), drive letters (`C:\`) and URLs are **not allowed**. Included directories are scanned recursively.
- `maxDepth`: max directory depth to scan; default **3**, range **1-20**.
- `fileThreshold`: **warn** (not fail) if more than this many files are loaded; default **30**, range **1-10000**. Meant to catch a large directory included by mistake.
- The project's `exclude` patterns also apply to included directories.
- Several projects may include the same folder (e.g. `../shared/specs.c4` in both `cloud` and `externals`): both projects load those definitions. This is the documented way to share a specification.
- A file included by a project does not fall into `default` even if it lies outside every project folder.

Sources: https://likec4.dev/config/ and https://likec4.dev/config/multi-projects/ (LikeC4 1.61.1)

## exclude and symlinks

- Default when `exclude` is not given: `["**/node_modules/**"]`. Patterns use **picomatch** syntax. The default applies only when no pattern is given, so if you set `exclude`, list `"**/node_modules/**"` yourself if you still need it.
- Symlinks to shared files (`cloud/specs.c4 -> ../shared/specs.c4`) are a documented alternative, but the docs say `include` is "generally preferred over symlinks as it's more portable and easier to manage".

Sources: https://likec4.dev/config/ and https://likec4.dev/config/multi-projects/ (LikeC4 1.61.1)

## Config extends is styles-only

- `extends` (string or array, paths relative to the declaring config, recursive) works **only in JSON configs** and merges **only `styles`**; every other field (including `include`, `exclude`, `name`) comes from the root config. A TypeScript config ignores `extends`: import shared styles instead (`defineStyle`).

Source: https://likec4.dev/config/ (LikeC4 1.61.1)

## Corrections to likec4-dsl

- **"Short names are file-scoped; scope does not carry across files; cross-file references require the full FQN"** (SKILL.md rule 9, model.md): the 1.61.1 docs say no such thing. They say all files merge into one model, top-level elements are global, and inside `extend cloud { }` a sibling defined in another file resolves by short name (`service2 -> service1 // ✅ service1 is known inside 'cloud'`). What *is* documented as FQN-only is the **target of `extend`** ("An extended element must be referenced by its fully qualified name"). Recommending full FQNs across files is safe advice, not a documented rule.
- **"`name` (required)"** (configuration.md): the docs say "If you omit `name`, LikeC4 uses the name of the folder"; only the JSON schema marks it required (still set it).
- **Config file is presented as required for a project** (SKILL.md Workflow step 1): the docs say "The config file is optional"; without it all files belong to project `default`.
- **Config file names** (SKILL.md rule 1 lists `.likec4rc`, `likec4.config.{ts,js,json}`): the full list also includes `.likec4.config.json` and `likec4.config.{mts,cts,mjs,cjs}`; JSON configs are parsed as JSON5.
- **"extend api -> queue "publishes" is ambiguous when async and sync typed relations exist"** (SKILL.md): per the docs, kind is part of the identity "(if specified)", and `extend frontend -> api "Makes requests"` is documented as extending the **untyped** relation, distinct from `-[sync]->`. Direction (`->` vs `<->`) is also part of identity, which likec4-dsl omits. Also: relationship `extend` does not work for deployment relationships.
- **Project membership "nearest config file"** is right but incomplete: nested projects take their files away from the parent, files in no project and not `include`d go to `default`, and discovery skips `node_modules` and `.git`.

Sources: https://likec4.dev/dsl/extend/, https://likec4.dev/dsl/references/, https://likec4.dev/config/, https://likec4.dev/config/multi-projects/ (LikeC4 1.61.1)
