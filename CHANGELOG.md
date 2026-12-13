# Changelog

Each skill is versioned on its own: `<skill>@<framework version>-<revision>`, one git tag per release.

## camunda-forja@8.10-1 (2026-12-13)

- First release, for Camunda 8.10: a short skill with only the topics where answers failed (job leasing, Spring Boot starter upgrade, process instance migration, centralized secrets, one Camunda Process Test assertion). The official Camunda skills (`camunda/skills` at commit `95b1455`) were measured first and did not improve the answers, so they are not included.
- Blind evals: 71.4 % without the skill, 94.3 % with it on five cases it had not seen. One case scored lower with the skill, 86 % against 93 % ([results](evals/camunda-forja/resultados.md)).
- License: CC BY-SA 4.0, unlike the other skills, because it adapts CC BY-SA 3.0 documentation.

## archunit-forja@1.5.1-1 (2026-12-12)

- First release, for ArchUnit 1.5.x (current 1.5.1). There is no official ArchUnit skill: forged from scratch from the official user guide (JUnit 6/5/4 artifacts, import and cache, `junit.testFilter`, package identifiers, architectures and slices, frozen rules and their store, missing classes, `archunit.properties`).
- Blind evals: 81.6 % without the skill, 93.0 % with it on five cases written after the first measurement (95.0 % vs 83.3 % on all twelve measuring cases), no case worse ([results](evals/archunit-forja/resultados.md)).

## likec4-forja@1.61.1-1 (2026-12-12)

- First release, for LikeC4 1.61.1: the official `likec4-dsl` skill from `likec4/likec4` at `v1.61.1` (commit `2339a2b`), unchanged, plus the forja layer (dynamic views, deployment, multi-file models and projects, CLI and CI, extend, metadata and diffs).
- Blind evals: official skill alone 36.8 %, with the forja layer 100 % on five cases it had not seen; the combined skill scores the same as both skills installed side by side ([results](evals/likec4-forja/resultados.md)).

## lombok-forja@1.18.48-1 (2026-12-12)

- First release, for Project Lombok 1.18.x (current 1.18.48). There is no official Lombok skill: forged from scratch from the official documentation.
- Blind evals: 89.0 % without the skill, 97.3 % with it, on cases it had not seen ([results](evals/lombok-forja/resultados.md)).
