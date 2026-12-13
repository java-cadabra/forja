# Camunda Spring Boot Starter: moving to 8.10

Read this when you change the starter's version, meet old property names or environment variables, or see different JSON after a patch upgrade.

## Artifact and Spring Boot version

| Artifact (`io.camunda`, 8.10.x) | Bundled Spring Boot | Also compatible | JDK |
|---|---|---|---|
| `camunda-spring-boot-starter` | **4.1.x** | 4.2.x | 17+ |
| `camunda-spring-boot-4-starter` | 4.1.x (identical to the previous one) | 4.2.x | 17+ |
| `camunda-spring-boot-3-starter` | 3.5.x | — | 17+ |

Spring's open source support for 3.5.x ended in June 2026. Camunda keeps releasing patches for its Spring Boot 3 starter until Spring's commercial support ends.

Source: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/getting-started/#version-compatibility (Camunda 8.10)

## Legacy property names

The starter **still reads** legacy properties when their replacement is not set, and logs a warning at startup. So an old `application.yml` keeps working. Rename them when you upgrade, because a legacy property can also override the defaults of a mode (`camunda.client.mode`).

| Legacy | Replacement |
|---|---|
| `camunda.client.zeebe.grpc-address`, `zeebe.client.broker.gateway-address` | `camunda.client.grpc-address` |
| `camunda.client.zeebe.rest-address`, `zeebe.client.broker.rest-address` | `camunda.client.rest-address` |
| `zeebe.client.security.plaintext` | none: use `http://` or `https://` in the address |
| `camunda.client.cluster-id`, `zeebe.client.cloud.cluster-id` | `camunda.client.cloud.cluster-id` |
| `zeebe.client.cloud.client-id`, `zeebe.client.id` | `camunda.client.auth.client-id` |
| `zeebe.client.cloud.client-secret`, `zeebe.client.secret` | `camunda.client.auth.client-secret` |
| `camunda.client.zeebe.defaults.*` | `camunda.client.worker.defaults.*` |
| `camunda.client.zeebe.override.<job-type>.*`, `zeebe.client.worker.override.<job-type>.*` | `camunda.client.worker.override.<job-type>.*` |

Full list: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/properties-reference/#deprecated-properties

## Environment variables

`CAMUNDA_GRPC_ADDRESS`, `CAMUNDA_CLIENT_ID` and `CAMUNDA_CLIENT_SECRET` are read only by the plain Java client and **do not apply to the starter**. Use the variable of the Spring property, without dashes: `CAMUNDA_CLIENT_GRPCADDRESS`, `CAMUNDA_CLIENT_RESTADDRESS`, `CAMUNDA_CLIENT_AUTH_CLIENTID`.

Source: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/configuration/#legacy-property-names (Camunda 8.10)

## JSON mapper change in 8.10.12

Before 8.10.12 the starter ignored a Jackson 2 `ObjectMapper` auto-configured by Spring Boot or a library and used Camunda's default mapper. 8.10.12 fixes that, which can **change the JSON your workers write**: for example, `java.util.Date` goes from epoch milliseconds to an ISO string. Check the variables that gateways and other workers read.

To keep the previous behaviour while you adapt:

```yaml
camunda:
  client:
    use-bare-object-mapper: true   # or CAMUNDA_CLIENT_USEBAREOBJECTMAPPER=true
```

Available from 8.10.12, `false` by default, deprecated and **removed in 8.11**. Your own `JsonMapper` or `ObjectMapper` bean is used either way.

Source: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/configuration/#keep-the-default-camunda-json-mapper (Camunda 8.10)
