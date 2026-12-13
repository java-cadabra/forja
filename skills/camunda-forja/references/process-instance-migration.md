# Process instance migration

Read this when you write or review a migration plan for running instances.

## Build the plan

Go through the current state of the instance, not only its active tasks:

| In the running instance | In the plan |
|---|---|
| Active element (task, call activity…) | Map it. Same element type only |
| Active embedded or ad-hoc subprocess | Map the subprocess too, not only what is inside |
| Parallel or inclusive join still waiting, with a branch already there | Map the **gateway** and **each sequence flow already taken** |
| Message catch event whose target has the **same message name** | Map it: **mandatory** |
| Other catch events (timer, signal…) | Map to keep the subscription; omit to close it and open the target's |
| Process ID | No mapping needed |

A plan that breaks a rule is rejected as a whole: the migration is transactional and the instance stays as it was.

Source: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-migration/ (Camunda 8.10)

## Joining gateways

Example: `flow1` has been taken after `A` and the instance waits at `gateway1` while `B` is active. Version 2 adds `C` before the join. The plan needs:

```text
B         -> B
gateway1  -> gateway2
flow1     -> flow2      (sequence flow IDs, not elements)
```

The target gateway must have at least as many incoming flows as the source. `B` must still be completed for the instance to go through the gateway. (Deduced, not stated in the docs: `C` does not run for the branch that had already reached the join.)

Source: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-migration/#migrate-joining-parallel-and-inclusive-gateways (Camunda 8.10)

## Catch events

- **Mapped**: the subscription is kept. A mapped timer keeps its remaining time, even if the target defines another duration.
- **Not mapped**: the source subscription is closed and the target's is opened. A timer starts again.
- **Exception, messages**: with the same message name on both sides you must map them; a message catch event cannot be re-created under the same name. Omit the mapping only when the message name changes.
- Each source maps once, two sources cannot share a target, and the event type cannot change. Interrupting ↔ non-interrupting is allowed.
- **Compensation boundary events**: an event added in the target only gets a subscription for activities that are active or not started. It does not cover those already completed. To keep the compensation of a completed activity, map its existing compensation event.

Source: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-migration/#deal-with-catch-events (Camunda 8.10)

## What does not change

Jobs are not re-created, and expressions and input mappings are not evaluated again: an active service task keeps its **old job type**, and variables and user tasks keep their values. To get a job with the new definition, use process instance modification to terminate and activate the element (new keys).

Source: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-migration/#jobs-expressions-and-input-mappings (Camunda 8.10)

## What cannot be migrated

- Moving an active element into a newly added subprocess, or out of its subprocess.
- Changing the element type, or the number of active elements.
- Turning an embedded subprocess into an event subprocess, or parallel multi-instance into sequential.

Alternatives: let those instances finish on the old version, or cancel them and create new ones that start at the right element with start instructions. The new instances have new keys, and you must supply the variables. Camunda recommends starting at arbitrary elements only for testing, so use it with care. Completed work is not part of the new instance, which includes its compensation (advice, not from the docs: check how you would undo it).

Test the plan first on a non-production cluster or with Camunda Process Test.

Sources: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-migration/#limitations · https://docs.camunda.io/docs/8.10/components/concepts/process-instance-creation/#run-process-segment (Camunda 8.10)
