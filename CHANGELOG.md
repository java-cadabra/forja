# Changelog

Each skill is versioned on its own: `<skill>@<framework version>-<revision>`, one git tag per release.

## likec4-forja@1.61.1-1 (2026-12-12)

- First release, for LikeC4 1.61.1: the official `likec4-dsl` skill from `likec4/likec4` at `v1.61.1` (commit `2339a2b`), unchanged, plus the forja layer (dynamic views, deployment, multi-file models and projects, CLI and CI, extend, metadata and diffs).
- Blind evals: official skill alone 36.8 %, with the forja layer 100 % on five cases it had not seen; the combined skill scores the same as both skills installed side by side ([results](evals/likec4-forja/resultados.md)).

## lombok-forja@1.18.48-1 (2026-12-12)

- First release, for Project Lombok 1.18.x (current 1.18.48). There is no official Lombok skill: forged from scratch from the official documentation.
- Blind evals: 89.0 % without the skill, 97.3 % with it, on cases it had not seen ([results](evals/lombok-forja/resultados.md)).
