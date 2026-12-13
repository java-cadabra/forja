# Centralized secrets: `camunda.secrets.*`

Read this when a process needs an API key or password, when you move from `{{secrets.X}}`, or when a job has a `SECRET_RESOLUTION_ERROR` incident.

## Two independent mechanisms

| | `=camunda.secrets.NAME` (recommended) | `{{secrets.NAME}}` (legacy) |
|---|---|---|
| Resolved by | Orchestration Cluster, before handing over the job | Connector runtime |
| Values come from | The cluster's secret store | The connector runtime's providers, such as its environment variables |
| Works for your own job workers | Yes | No |
| Status | New | Still fully supported in existing models |

Neither reads the other's values by default. For a gradual migration, `camunda.connector.secret-resolver.legacy.mode=FALLBACK` makes the connector runtime look in the new store for what its providers do not have.

Source: https://docs.camunda.io/docs/8.10/components/concepts/secrets/ (Camunda 8.10)

## Docker Compose with secret files

One file per secret: the file name is the secret's name and the content is **only the value** (not `NAME=value`), in UTF-8 without BOM. One trailing newline is ignored.

Camunda's own Compose already does this. In your own file, mount the directory in the **cluster's** container, not in Connectors:

```yaml
services:
  camunda:
    environment:
      - CAMUNDA_SECRETS_STORES_FILE_DEFAULT_PATH=/etc/camunda/secrets
    volumes:
      - ./secrets:/etc/camunda/secrets:ro
```

- The property is `camunda.secrets.stores.file.default.path`. There is one store per physical tenant and its ID must be `default`.
- On native Linux the container user (**UID 1001**) must be able to enter the directory and read the files.
- Keep `secrets/` out of git. The files are plain text, meant for **local development**. In production use a suitable store, such as AWS Secrets Manager or GCP Secret Manager.

Source: https://docs.camunda.io/docs/8.10/self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling/#use-centralized-secrets (Camunda 8.10)

## Write the reference

```feel
=camunda.secrets.API_TOKEN
="Bearer " + camunda.secrets.API_TOKEN
=camunda.secrets.`db-password`
```

- A name with a dash needs **backticks**: without them FEEL subtracts `password` from `db`.
- Use it in input mappings of elements that create a job, or in connector fields. It must be an expression: a quoted string is rejected at deployment, and so is a reference inside a list.
- One input mapping per secret. A second mapping that reads the first one's *variable* gets the placeholder text, not the value.
- Operate shows `camunda.secrets.NAME`. The worker receives the real value: do not log it or return it as a variable.

Sources: https://docs.camunda.io/docs/8.10/components/concepts/secret-resolution/ · https://docs.camunda.io/docs/8.10/components/concepts/variables/#secret-references-in-input-mappings (Camunda 8.10)

## Changes and cache

Resolved values are cached (`camunda.secrets.cache.ttl`). In Camunda's Docker Compose a changed or deleted file can take up to **20 minutes** to have effect. To clear the cache at once, restart the cluster's container (`docker compose restart orchestration` in the official files).

## `SECRET_RESOLUTION_ERROR`

A missing, forbidden or invalid secret fails at once, without retries, and creates an incident on the job. No worker receives it meanwhile. An unavailable store is retried with backoff first (3 attempts by default). With no store configured, every reference fails as not found.

1. Read the incident: `Failed to resolve secret 'X'` is a lookup failure. One that names a job key and a variable path is an injection failure: fix the mapping or the variable.
2. For lookup failures, search the cluster log for `failed permanently` to see the cause: `NOT_FOUND`, `ACCESS_DENIED`, `INVALID_REF` or `UNREADABLE`.
3. Fix it. No redeployment is needed.
4. **Resolve the incident** in Operate. Creating the secret does not resolve it.
5. Keep a worker of that job type connected: resolution is only tried again when a worker activates the job, so without one the incident does not come back even if the secret is still missing.

Camunda's `SECRET` authorizations apply to the secrets API, not to this resolution: they never cause this incident.

Source: https://docs.camunda.io/docs/8.10/components/concepts/secret-resolution-incidents/ (Camunda 8.10)
