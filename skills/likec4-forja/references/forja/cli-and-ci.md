# LikeC4 1.61.1: CLI in CI, exports, builds and publishing

Small print of the `likec4` CLI and the `likec4/actions` GitHub Action that `likec4-dsl` omits or gets wrong: exit codes, exact flags and defaults, short-option clashes, Playwright, base paths and SPA fallback on GitHub Pages. Read it when writing CI pipelines, export/build commands or deployment workflows; for DSL syntax use `likec4-dsl`.

## Runtime requirements and invocation

- Node.js **22.23.3 or newer** ("likec4 requires Node.js 22.23.3 or newer"); in GitHub Actions use `actions/setup-node` with `node-version: 22`. Without Node.js, use the Docker image.
- In an npm project install as dev dependency (`npm i -D likec4`) and run `npx likec4 ...`; the lockfile pins the version. Without it, pin explicitly (`npx likec4@<version> build ...`) so a new release cannot change CI output.
- `[path]` (last argument) defaults to the current directory, or to the `LIKEC4_WORKSPACE` env var.
- Global options: `--help, -h`, `--version, -v`, `--verbose`.
- Graphviz: `--use-dot` / `--use-dot-bin` uses the local `dot` binary instead of bundled WASM; `false` by default, **`true` when inside a container**. Recommended for large diagrams.
- `likec4 start|build|preview`, `export png/jpg`, `gen react`, `gen webcomponent` can read options from `likec4.app.config.ts` (experimental); `--app-config <file>` / `--no-app-config`.

Source: https://likec4.dev/tooling/cli/ , https://likec4.dev/guides/publish/ (LikeC4 1.61.1)

## Short options mean different things per command

In scripts, prefer long option names.

| Short | Meaning |
|---|---|
| `-o` | `--output` in `build`, `preview`; `--outdir` in `export png/jpg/drawio`, `gen dot/d2/mermaid/plantuml`, `gen leanix`, `sync`; `--outfile` in `export json`, `gen react/webcomponent/model` |
| `-p` | `--project` everywhere, except `mcp` where it is `--port` |
| `-f` | `--filter` in `export png/jpg`; `--file` in `validate`; `--format` in `list-icons` |
| `-t` | `--title` in `start`, `build`; `--timeout` in `export png/jpg` |
| `-w` | `--webcomponent-prefix` in `start`, `build`, `gen webcomponent`; `--watch` in `lsp` |

Long names differ too: `build` output is `--output`; exports use `--outdir`. `export png/jpg` also accept `--output` for compatibility; **`export drawio` does not**.

Source: https://likec4.dev/tooling/cli/ (LikeC4 1.61.1)

## validate: flags, exit codes, JSON

Checks syntax and semantic errors **and layout drift** (manual layouts that no longer match the model).

| Option | Effect |
|---|---|
| `path` | workspace (default: current directory) |
| `--project, -p` | project whose **layout drift** is validated (multi-project workspace); it does not restrict error reporting |
| `--file, -f` | only report errors/warnings from these files (repeatable) |
| `--no-layout` | skip layout drift validation |
| `--max-warnings N` | fail when there are **more than N** warnings; `0` fails on any warning (default: unlimited) |
| `--json` | JSON with `valid`, `errors`, `warnings`, `maxWarnings`, `stats` (error and warning counts) |

- Exit `0` when valid; exit `1` when there are errors, or more warnings than `--max-warnings` allows.
- Without `--max-warnings`, warnings are printed but never fail the check.
- Each JSON error/warning has `message`, `file`, `line`, `range`.

```sh
npx likec4 validate --max-warnings 0
npx likec4 validate --json --file src/model.c4
```

Source: https://likec4.dev/tooling/cli/ , https://likec4.dev/guides/validate-your-model/ (LikeC4 1.61.1)

## format / format --check

Formats `.c4` files **in place**. Alias: `likec4 fmt`.

| Option | Effect |
|---|---|
| `path` | workspace (default: current dir; falls back to `LIKEC4_WORKSPACE`) |
| `--project, -p` | only these projects (repeatable) |
| `--files` | only these files (repeatable). Note: `--files`, not `--file` as in `validate` |
| `--check` | report files needing formatting, write nothing; **exit 1** if any file needs formatting |

```sh
likec4 format --check
likec4 format --files src/model.c4 --files src/views.c4
```

Source: https://likec4.dev/tooling/cli/ , https://likec4.dev/guides/validate-your-model/ (LikeC4 1.61.1)

## CI check on pull requests

Three layers: `validate`, `format --check`, and team rules as Vitest tests over the model API (`LikeC4.fromWorkspace('.')` + `computedModel()`, or a pre-generated `likec4 gen model -o ./test/likec4-model.ts` in Vitest global setup for faster tests). Each step fails the job on non-zero exit; other CI systems run the same commands.

```yaml
- uses: actions/setup-node@v7
  with:
    node-version: 22 # likec4 requires Node.js 22.23.3 or newer
    cache: npm
- run: npm ci
- run: npx likec4 validate --max-warnings 0
- run: npx likec4 format --check
- run: npx vitest run
```

Source: https://likec4.dev/guides/validate-your-model/ (LikeC4 1.61.1)

## export png / jpg (Playwright)

Starts a local web server and takes screenshots with **Playwright**; if Playwright is missing, you are prompted with the install command. For CI, follow Playwright's CI docs or use the GitHub Action. `export jpg` = same options plus `--quality`.

| Option | Default / note |
|---|---|
| `--outdir, -o` | if omitted, images are saved **next to sources**; `--output` accepted as alias |
| `--project, -p` | by name or path; default: all projects |
| `--theme` / `--dark` / `--light` | `light` default |
| `--seq, --sequence` | sequence layout for dynamic views |
| `--flat, --flatten` | flatten images in outdir, ignoring source structure |
| `--filter, -f` | view id patterns, repeatable, combined with OR |
| `--quality, -q` | JPEG 1-100, default 80 (jpg only) |
| `--ignore, -i` | continue if some views fail |
| `--timeout, -t` | Playwright timeout in **seconds**, default 15 |
| `--max-attempts` | default 3; `1` = no retry |
| `--server-url` | use an existing server instead of starting one (then `--customization` is not used) |
| `--chromium-sandbox` | enable Chromium sandbox |
| `--notation`, `--notation-position` (`top-left`,`top-right`,`bottom-left`,`bottom-right` default), `--notation-text` (`short` default, `full`, `kind`) | include view notation |
| `--description` | include view title and Markdown description |
| `--use-dot` | see above |

```sh
likec4 export jpg -o ./assets --quality 90
```

Source: https://likec4.dev/tooling/cli/ (LikeC4 1.61.1)

## export json / markdown / drawio

- **json**: `--outfile, -o` (default `likec4.json` in the current dir; `.json` appended if missing), `--project, -p`, `--skip-layout` (views computed but without positions, faster), `--pretty`, `--use-dot`. One project → its model; several → an **array** of models.
- **markdown**: writes a `README.md` into each project folder with every view as Mermaid. `--project, -p` (by name), `--force` (overwrite a `README.md` not generated by this command), `--use-dot`. Projects without views are skipped; description from `metadata.description` in the project config.
- **drawio**: one `.drawio` per view. `--outdir, -o` (default: `path`), `--all-in-one` (one file, views as tabs), `--roundtrip` (apply layout, stroke colors/widths and waypoints from round-trip comment blocks in `.c4`), `--uncompressed` (if Draw.io fails to open the compressed default), `--profile default|leanix` (default `default`), `--project, -p`, `--use-dot`. Requires layout. **Import from Draw.io is not supported.**

```sh
likec4 export json --pretty --skip-layout -p my-project -o ./generated/likec4.json src/likec4
likec4 export drawio --profile leanix -o ./diagrams
```

Source: https://likec4.dev/tooling/cli/ (LikeC4 1.61.1)

## gen (aliases generate, codegen)

- `gen mermaid` (alias `mmd`), `gen dot`, `gen d2`, `gen plantuml` (alias `puml`): one file per view, keeping source folder structure; `--outdir, -o` (default: `path`, next to sources), `--use-dot`.
- `gen react -o likec4.jsx`, `gen webcomponent -o likec4.js` (aliases `wc`, `webcomp`), `gen model -o likec4-model.ts` (alias `ts`): take `--outfile, -o` (also `--output`), `--project, -p`, `--use-dot`.
- `gen <name>`: a custom generator from the project config.
- `gen views-data` (alias `views`) is **deprecated**: use `gen model`.

Source: https://likec4.dev/tooling/cli/ (LikeC4 1.61.1)

## build and preview

`build` (calls `vite build`) options: `--output, -o` (default `dist` **in the workspace**), `--base, --base-url`, `--use-hash-history`, `--use-dot`, `--no-build-webcomponent` (web component is built by default), `--webcomponent-prefix, -w` (default `likec4`), `--title, -t` (default "LikeC4"), `--output-single-file`, `--public, --public-dir` (copied as-is; preserved with single file), `--theme light|dark` (default: system), `--customization`, `--app-config`.

- The site is **strictly bound to its base path** (`/` default). Under a sub-path without `--base /architecture/` the page loads **blank** (assets requested from `/assets/...`). `--base "./"` builds a relocatable site.
- Default routing is path-based (`/view/index`): the host must answer every path with `index.html` (SPA fallback) or view links 404. `--use-hash-history` puts the view in the hash (`/#/view/index`).
- `--output-single-file`: one self-contained HTML file; **always** uses hash navigation.
- `preview` (`--output, -o`, `--base`, `--listen, -l` default `localhost`, `--app-config`) serves the **built** files, not sources. Pass the same `--base` as the build (or set it in app config). `preview` **always** answers unknown paths with `index.html`, so it does not reveal whether your host has SPA fallback.
- Dev server (`start`/`serve`/`dev`): `--port` default 5173 (or `PORT`), `--hmr-port` (or `HMR_PORT`), `--listen, -l` default `localhost` (`0.0.0.0` inside a container), `--allowed-host` (repeatable; default allows all), `--no-react-hmr` (CI/static previews).

```sh
npx likec4 build -o ./dist --base /architecture/
npx likec4 preview -o ./dist --base /architecture/
```

Source: https://likec4.dev/tooling/cli/ , https://likec4.dev/guides/publish/ (LikeC4 1.61.1)

## Deploy to GitHub Pages

Settings → Pages → Source = **GitHub Actions**. Key steps of the documented workflow (`permissions: contents: read, pages: write, id-token: write`; `concurrency: group: pages, cancel-in-progress: false`):

```yaml
- uses: actions/setup-node@v7
  with:
    node-version: 22
- id: pages
  uses: actions/configure-pages@v6
- name: Build
  # base_path is "/<repo>" for a project site, empty with a custom domain
  run: npx likec4@1.60.0 build -o ./dist --base "${{ steps.pages.outputs.base_path }}/"
- name: Serve index.html for unknown paths
  run: cp ./dist/index.html ./dist/404.html
- uses: actions/upload-pages-artifact@v5
  with:
    path: ./dist
# deploy job: needs build, environment github-pages, uses actions/deploy-pages@v5
```

- Project site lives under `/<repo>/` → needs `--base /<repo>/`; `configure-pages` provides it (empty with a custom domain).
- GitHub Pages has **no SPA fallback** but serves `404.html` for unknown paths: copy `index.html` to `404.html`, or build with `--use-hash-history` and skip it.
- Pin the CLI version (`likec4@x.y.z`, use the version you run locally) or use `npm ci` + `npx likec4 build` with the lockfile.
- Other static hosts (Netlify, Cloudflare Pages, GitLab Pages, S3, nginx): same two checks, base path and SPA fallback (or hash history).

Source: https://likec4.dev/guides/publish/ (LikeC4 1.61.1)

## likec4/actions@v1 GitHub Action

All inputs optional; **by default it builds a website to `dist`**.

| Input | Values |
|---|---|
| `action` | `build`, `export`, `codegen` |
| `export` | instead of `action: export`: `png` (default) or `json` |
| `codegen` | instead of `action: codegen`: `react` (default), `webcomponent`, `ts`, `dot`, `d2`, `mermaid`, `mmd` |
| `path` | sources path in repo (root otherwise) |
| `output` | output directory/file |
| `base` | base URL for the website |
| `use-dot-bin` | `'true'` → Graphviz `dot` binary |
| `use-hash-history` | `'true'` → `/#/view` navigation |
| `webcomponent-prefix` | for `build` and `codegen: webcomponent` |
| `likec4-version` | e.g. `latest`; default is the version **bundled with the action** |

- `action: build` also copies `index.html` to `404.html` in the output (SPA routing on GitHub Pages).
- The action's bundled CLI can lag behind the latest release; the docs prefer `npx` so you control LikeC4 and Node versions, or set `likec4-version`.
- The action cannot export jpg, drawio or markdown (`export` accepts only `png` or `json`).

```yaml
- uses: likec4/actions@v1
  with:
    export: png
    path: src/likec4
    output: out/images
    use-dot-bin: 'true'
```

Source: https://likec4.dev/tooling/github/ , https://likec4.dev/guides/publish/ (LikeC4 1.61.1)

## Corrections to likec4-dsl

- `build` "alias: `bundle`": not in the 1.61.1 docs; documented aliases are only for `start` (`serve`, `dev`). Use `likec4 build`.
- Generators: the docs name the command `likec4 gen` with aliases `generate` and `codegen` ("The command has two aliases, `likec4 generate` and `likec4 codegen`"); `gen` is canonical.
- `list-icons --group`: groups are "`aws`, `azure`, `gcp`, `md`, `tech` or `bootstrap`"; likec4-dsl omits `md`.
- `export drawio` output: only `--outdir, -o`; "`export drawio` does not" accept `--output` (the compatibility alias exists only for `export png/jpg`).
- `export png --filter`: docs say "Include views with ids matching given patterns (repeatable); multiple patterns are combined with OR"; they do not call them globs. Missing options worth knowing: `--ignore`, `--max-attempts`, `--server-url`, `--quality` (jpg).
- `validate --project` does not scope error reporting: it selects the "project to validate layout drifts of"; use `--file` to scope reported diagnostics.
- Minimum version: likec4-dsl asks for CLI `>= 1.53.0`; the 1.61.1 docs state no minimum CLI version but require **Node.js 22.23.3 or newer**.

Source: https://likec4.dev/tooling/cli/ (LikeC4 1.61.1)
