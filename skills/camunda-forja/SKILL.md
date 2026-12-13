---
name: camunda-forja
description: "Camunda 8.10 small print that models get wrong - job leasing (withLease, INVALID_STATE, stuck leased jobs), Camunda Spring Boot Starter 8.10 upgrade (bundled Spring Boot version, legacy camunda.client.zeebe.* and zeebe.client.* properties, ObjectMapper change in 8.10.12), process instance migration plans (joining gateways, message events), centralized camunda.secrets.* secrets and SECRET_RESOLUTION_ERROR, and hasNotActivatedElements in Camunda Process Test. Use it when code, BPMN, config or questions touch any of these in Camunda 8.10."
license: "CC BY-SA 4.0 (see LICENSE); adapted from the Camunda 8 documentation, CC BY-SA 3.0 (see NOTICE.md)"
paths: ["**/*.bpmn", "**/*Worker.java", "**/pom.xml", "**/build.gradle*", "**/application*.y*ml", "**/application*.properties", "**/*compose*.y*ml"]
metadata:
  framework-version: "8.10"
  forja-revision: "1"
  forja-version: "8.10-1"
---

# Camunda 8.10: what is easy to get wrong

You already know Camunda 8 well: workers, BPMN errors, retries, messages, process tests. This skill covers only the points where answers measurably failed on 8.10. Everything in it was checked against the official **8.10** documentation, and each reference section ends with its URL.

## How to work
1. If the task touches a row of the table, **read that reference before answering**. Read only the one you need.
2. For anything else, rely on what you know and say when you are unsure about 8.10. This skill not mentioning a feature does not mean it does not exist.
3. If a detail is not here, give the official URL instead of inventing a property, flag or error code.

## Need… → read
| You need to… | Read |
|---|---|
| Reject the late answer of a timed-out worker, `withLease`, leased jobs nobody picks up, roll leasing out or back | `references/job-leasing.md` |
| Upgrade the Spring Boot starter to 8.10, choose the artifact, old property names, environment variables, JSON that changed after a patch | `references/spring-boot-starter-upgrade.md` |
| Write or review a migration plan for running process instances | `references/process-instance-migration.md` |
| Keep API keys out of BPMN with `camunda.secrets.*`, mount secret files, fix `SECRET_RESOLUTION_ERROR` | `references/centralized-secrets.md` |

## Facts that are often wrong (8.10)
- **Starter**: `camunda-spring-boot-starter` 8.10.x bundles **Spring Boot 4.1.x** (not 4.0.x) and is compatible with 4.2.x. For 3.5.x use `camunda-spring-boot-3-starter`.
- **Legacy properties still work**: `camunda.client.zeebe.*` and `zeebe.client.*` are read when the replacement is not set, with a startup warning. They are not silently ignored. Rename them anyway: they can override mode defaults.
- **8.10.12 changes worker JSON**: the starter now uses an auto-configured Jackson 2 `ObjectMapper`, so for example `java.util.Date` becomes an ISO string.
- **Job lease**: opt-in with `withLease`. A stale token is rejected with `INVALID_STATE`, which is expected: do not retry. It fences commands sent to Camunda, **not** your external side effects, so idempotency is still needed.
- **A lease is permanent for the job**: workers without a lease never receive it again, with no error and no incident. Waiting for the timeout does not help.
- **Migration, joining gateway**: if a branch has already reached a waiting parallel or inclusive join, map the gateway **and the sequence flow already taken**.
- **Migration, message events**: if source and target catch events have the same message name, mapping them is **mandatory**. The "close and reopen the subscription" behaviour does not apply to them.
- **Centralized secrets** are resolved by the Orchestration Cluster, not by Connectors: mount the files in the cluster's container. Values are cached, and in the official Docker Compose a change can take up to 20 minutes.
- **After creating a missing secret, resolve the incident**: creating it is not enough.
- **Camunda Process Test**: assertions wait (10 s by default), but **`hasNotActivatedElements` does not wait**. Put it after an assertion that does, such as `isCompleted()` or `hasCompletedElements(..)`; otherwise it can pass before the process gets there. Source: https://docs.camunda.io/docs/8.10/apis-tools/testing/assertions/
