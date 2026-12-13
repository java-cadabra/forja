# Job leasing

Read this when a slow worker may answer after its job timed out, when you enable `withLease`, or when jobs stay unactivated after turning it off.

## What it solves, and what it does not

When a job times out, Zeebe hands it to another worker. Without a lease, Zeebe only checks that the job is still activated, not which activation the command comes from, so the late answer of the first worker can win. With a lease, each activation gets its own opaque `jobLeaseToken`, and the superseded one is rejected whatever the arrival order.

It does **not** stop two workers from running the same code. Job delivery is at least once, so a payment or an email still needs idempotency (for example, an idempotency key in the external system).

Source: https://docs.camunda.io/docs/8.10/components/concepts/job-workers/#job-leasing (Camunda 8.10)

## Enable it

Java client:

```java
client.newWorker()
    .jobType("process-payment")
    .handler((jobClient, job) -> {
        // ...
        jobClient.newCompleteCommand(job).send(); // built from the job: carries the token
    })
    .withLease(true)
    .open();
```

If you build the command from the key, pass the token yourself: `newCompleteCommand(job.getKey()).withJobLeaseToken(job.getJobLeaseToken())`.

Camunda Spring Boot Starter, for one job type or for all of them:

```yaml
camunda:
  client:
    worker:
      override:
        process-payment:
          with-lease: true
      # defaults:
      #   with-lease: true
```

The documentation is not consistent about streaming: the concepts page says leasing also applies to job streams (a leased job only matches streams opened with a lease), while the starter's property reference says `with-lease` "only applies to the polling path". If you combine `stream-enabled` and `with-lease` in the starter, say so and test it.

Sources: https://docs.camunda.io/docs/8.10/components/concepts/job-workers/#job-leasing · https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/properties-reference/ (Camunda 8.10)

## Which commands need the token

| Command on a leased job | Token |
|---|---|
| Complete, fail, throw error | **Required**. Missing or different → rejected with `INVALID_STATE` |
| Update timeout, retries or priority | Optional. Validated only if you send it |

A rejection for a lease mismatch means a newer activation has replaced yours. Do not retry the command, and log it at debug level.

Source: https://docs.camunda.io/docs/8.10/components/concepts/job-workers/#how-job-leasing-works (Camunda 8.10)

## Leasing is permanent for a job

Once any worker has leased a job, Zeebe never serves it again to a worker of that type without a lease. Polls and streams without a lease skip it silently. If every leasing worker stops, the instance looks stuck **with no incident**. The signal is the `skipped` action of the `zeebe.job.events.total` metric.

No operation removes a lease. To recover:
1. Run any worker of that type with `withLease` enabled until the leased jobs are drained, or
2. use process instance modification to terminate and reactivate the element, which creates a new job without a lease.

**Rollout**: aim for all workers of a type with a lease, or none. A mixed fleet works, but only as a transition: the instances without a lease never receive the leased jobs.

**Rollback**: drain the leased jobs of that type **before** going back to a version without a lease. Waiting for them to time out does not free them.

Source: https://docs.camunda.io/docs/8.10/components/concepts/job-workers/#leasing-is-permanent-for-a-job (Camunda 8.10)
