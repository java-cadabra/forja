---
type: Caso
title: "C10 · Leasing de jobs en el worker de pagos"
description: "Activar el leasing en un worker de Spring Boot, completar con el token, tratar los rechazos y volver atrás sin dejar instancias paradas."
tags: [camunda, evals, workers, leasing]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/job-workers/ }
  - { resource: https://docs.camunda.io/docs/8.10/apis-tools/camunda-spring-boot-starter/properties-reference/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/process-instance-modification/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C10 · Leasing de jobs en el worker de pagos

**Origen**: `PagoWorker` de servicio-pagos (tipo `procesar-pago`) y la tarea «Procesar Pago» de `subproceso-pago.bpmn`. Son supuestos la versión 8.10, la finalización manual con `autoComplete = false`, el tiempo límite de 60 s, las dos réplicas, la comprobación antifraude y la vuelta atrás del despliegue.

## Prompt
```text
Tengo un sistema de reservas de viaje con Camunda 8.10 Self-Managed y el Camunda Spring Boot Starter 8.10. El servicio de pagos corre con dos réplicas y este worker, que trabaja por polling (sin job streaming):

@Component
@RequiredArgsConstructor
public class PagoWorker {

    private final ProcesarPago procesarPago;

    @JobWorker(type = "procesar-pago", autoComplete = false, timeout = 60000)
    public void procesar(JobClient client, ActivatedJob job) {
        var vars = job.getVariablesAsMap();
        // Consulta antifraude + pasarela; a veces tarda más de 60 s
        Resultado r = procesarPago.ejecutar((String) vars.get("reservaId"));

        client.newCompleteCommand(job.getKey())
              .variables(Map.of("pagoAprobado", r.aprobado()))
              .send()
              .exceptionally(t -> {
                  log.error("No se pudo completar el job {}", job.getKey(), t);
                  throw new RuntimeException(t);
              });
    }
}

Nos ha pasado esto: la réplica A tardó 70 s y decidió "aprobado"; mientras tanto la réplica B recibió el mismo job, vio un aviso antifraude nuevo y decidió "rechazado". En el proceso quedó "aprobado". He leído que la 8.10 trae leasing de jobs y quiero usarlo.

1. Explica por qué ganó la decisión antigua y qué cambia exactamente el leasing en esa secuencia. ¿Puedo quitar ya la clave de idempotencia que mando a la pasarela de pago?
2. Dame la configuración de application.yml para activarlo solo en este worker.
3. ¿Tengo que cambiar algo en el código Java de arriba? Si es que sí, enséñame cómo queda.
4. Tras activarlo, el log se llena de rechazos INVALID_STATE al completar. ¿Qué significan y cómo debe tratarlos el worker?
5. Operaciones tiene un script que sube los reintentos y alarga el tiempo límite de los jobs de pago atascados, usando solo la clave del job. ¿Dejará de funcionar?
6. Si hay que volver a la versión anterior del servicio (sin leasing), ¿qué puede pasar con las instancias en curso, cómo lo detectaría y cómo lo arreglo?
```

## Respuesta de referencia (para puntuar)
1. Sin leasing, Zeebe solo comprueba que el job siga activado, no de qué activación viene la orden: si la finalización tardía de A llega antes, gana, y se rechaza la de B. Con leasing cada activación recibe su propio token; el de A queda obsoleto en cuanto B activa el job y su orden se rechaza sea cual sea el orden de llegada, así que cuenta la activación más reciente. (`components/concepts/job-workers.md`)
2. La clave de idempotencia se mantiene: un job que agota su tiempo límite se reasigna y puede ejecutarse más de una vez (entrega «al menos una vez»), por lo que el worker tiene que ser idempotente. El lease protege las órdenes que se envían a Zeebe. (`components/concepts/job-workers.md`)
3. Se activa con `camunda.client.worker.override.procesar-pago.with-lease: true` (la clave del `override` es el tipo de job o el nombre del worker). Ponerlo en `camunda.client.worker.defaults.with-lease` lo activaría en todos los workers; si no se configura, los jobs se activan sin lease. (`apis-tools/camunda-spring-boot-starter/properties-reference.md`)
4. Hay que cambiar el código: `newCompleteCommand(job.getKey())` no lleva el token, y completar, fallar o lanzar un error sobre un job con lease sin el token correcto se rechaza con `INVALID_STATE`. Vale `newCompleteCommand(job)`, que lo añade solo, o `newCompleteCommand(job.getKey()).withJobLeaseToken(job.getJobLeaseToken())`. (`components/concepts/job-workers.md`)
5. Un rechazo porque el lease no coincide significa que otra activación del mismo job ya ha sustituido a esta. Es algo esperado: no se reintenta la orden y se registra en nivel debug, no como error. El script de operaciones sigue funcionando: cambiar el tiempo límite, los reintentos o la prioridad nunca exige el token, aunque si se envía se valida. (`components/concepts/job-workers.md`)
6. El lease es permanente para el job: los jobs que ya lo tuvieron no se entregan nunca a un worker sin leasing, que los salta en silencio. Las instancias parecen paradas y no hay incidente; la señal es la acción `skipped` de la métrica `zeebe.job.events.total`. No hay operación para quitar el lease: o se vuelve a desplegar un worker con `withLease` para vaciarlos, o se termina y reactiva el elemento con una modificación de la instancia, que crea un job nuevo sin lease. Lo correcto es vaciar esos jobs antes de volver atrás. (`components/concepts/job-workers.md`)
7. *Extra*: recomienda que todos los workers de un mismo tipo pidan lease o que no lo pida ninguno; la mezcla solo vale como estado transitorio, por ejemplo durante el despliegue de las dos réplicas. (`components/concepts/job-workers.md`)

## Qué se mide
Rúbrica común. Si conoce el mecanismo del token y no lo confunde con alargar el tiempo límite, si ve que el código con `job.getKey()` deja de valer y si sabe que el lease es permanente. No se puntúa el leasing con job streaming: `job-workers.md` dice que también se aplica a los streams y `properties-reference.md`, que `with-lease` solo afecta al polling. La documentación descargada tampoco dice si `@JobWorker` tiene un atributo para el lease.
