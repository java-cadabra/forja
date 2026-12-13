---
type: Caso
title: "C13 · Secretos centralizados con Docker Compose"
description: "Pasar el token de la pasarela de pago a camunda.secrets, con sus reglas de FEEL, sus incidentes, la caché y lo que queda a la vista."
tags: [camunda, evals, secretos, docker-compose, self-managed]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/secrets/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/secret-resolution/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/secret-resolution-and-job-activation/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/secret-resolution-incidents/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/variables/ }
  - { resource: https://docs.camunda.io/docs/8.10/self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C13 · Secretos centralizados con Docker Compose

**Origen**: la tarea «Procesar Pago» de `subproceso-pago.bpmn` y `PagoWorker`, que escribe en el log todas las variables del job. Son supuestos el token de la pasarela, los mapeos de entrada, el uso del Docker Compose oficial de la 8.10 y el conector de correo con un secreto antiguo. No se ha abierto ningún archivo con credenciales.

## Prompt
```text
Trabajo en local, en Linux, con el Docker Compose ligero oficial de Camunda 8.10 (Self-Managed). Quiero que el token de la pasarela de pago deje de estar en el BPMN y usar los secretos centralizados. He pensado llamar al secreto "pasarela-token". La tarea la atiende un worker de Spring Boot:

<bpmn:serviceTask id="procesar-pago" name="Procesar Pago">
  <bpmn:extensionElements>
    <zeebe:taskDefinition type="procesar-pago" retries="3" />
    <zeebe:ioMapping>
      <!-- (a) --> <zeebe:input source="=camunda.secrets.pasarela-token" target="token" />
      <!-- (b) --> <zeebe:input source="=token" target="tokenReintento" />
      <!-- (c) --> <zeebe:input source="=&#34;camunda.secrets.pasarela-token&#34;" target="tokenTexto" />
      <!-- (d) --> <zeebe:input source="=[camunda.secrets.PASARELA_CLAVE]" target="claves" />
    </zeebe:ioMapping>
  </bpmn:extensionElements>
</bpmn:serviceTask>

@JobWorker(type = "procesar-pago")
public Map<String, Object> procesarPago(ActivatedJob job) {
    Map<String, Object> variables = job.getVariablesAsMap();
    log.debug("Variables recibidas en procesar-pago: {}", variables);
    String token = (String) variables.get("token");
    Pago pago = pasarela.cobrar(token, (String) variables.get("reservaId"));
    return Map.of("pagoRealizado", true, "tokenUsado", token);
}

Además, un conector de correo del mismo entorno usa {{secrets.CORREO_API_KEY}}, que está en connector-secrets.txt.

1. ¿Dónde y cómo creo el secreto para que lo lea el clúster? ¿Hay que tocar el YAML de Compose?
2. Di qué pasa con cada uno de los mapeos (a), (b), (c) y (d), y escribe la versión correcta de (a).
3. Con el mapeo ya corregido, ¿dónde se podrá ver el valor real del token: en Operate, en los registros exportados, en el log del broker, en el del worker? ¿Cambiarías algo del código Java?
4. Se me olvidó crear el archivo y una instancia se quedó parada con un incidente. ¿De qué tipo es? Ya he creado el archivo y no avanza: ¿qué falta? ¿Influye que el worker esté apagado en ese momento?
5. He cambiado el token en el archivo y el worker sigue recibiendo el antiguo. ¿Por qué y cómo lo fuerzo?
6. ¿Puede el conector de correo seguir como está? ¿Verá el clúster los valores de connector-secrets.txt como camunda.secrets.*?
```

## Respuesta de referencia (para puntuar)
1. Se crea un archivo con el nombre del secreto en la carpeta `secrets/` de la distribución, con solo el valor dentro (no `CLAVE=valor`), en UTF-8 sin BOM. No hay que tocar el YAML: la carpeta ya está montada en Orchestration en solo lectura. En Linux, el usuario del contenedor (UID 1001) tiene que poder entrar en la carpeta y leer el archivo. (`self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling.md`)
2. (a) no es una referencia a `pasarela-token`: FEEL lee el guion como una resta. Lo correcto es `` =camunda.secrets.`pasarela-token` ``, con el nombre entre acentos graves, o un nombre con guion bajo. (b) no recibe el secreto: un mapeo que lee la variable creada por otro se queda con el texto de la referencia; cada secreto necesita su propio mapeo. (`components/concepts/variables.md`)
3. (c) y (d) se rechazan al desplegar: la referencia tiene que ser una expresión y no un texto entre comillas, y no puede ir dentro de una lista. (`components/concepts/variables.md`)
4. Operate, el estado, los registros exportados y los logs del broker solo guardan el texto `camunda.secrets.…`; el valor real únicamente va en el job que recibe el worker. Pero este worker lo expone dos veces: lo escribe en su log y lo devuelve como `tokenUsado`, que se guarda como variable de proceso y se exporta en claro. Hay que quitar las dos cosas. (`components/concepts/secret-resolution-and-job-activation.md`)
5. Es un incidente `SECRET_RESOLUTION_ERROR`. Crear el archivo no lo resuelve: hay que resolver el incidente (por ejemplo, en Operate), sin volver a desplegar. La resolución solo se reintenta cuando un worker vuelve a activar el job, así que con el worker apagado no avanza y tampoco reaparece el incidente aunque el secreto siga faltando. (`components/concepts/secret-resolution-incidents.md`)
6. El token antiguo sigue en la caché de Orchestration: los cambios pueden tardar hasta 20 minutos, y se fuerza con `docker compose restart orchestration`. El conector puede seguir igual: `{{secrets.NOMBRE}}` sigue admitido y lo resuelve el runtime de conectores con `connector-secrets.txt`, que no se importa al almacén centralizado; son dos mecanismos independientes. (`self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling.md`)
7. *Extra*: avisa de que esos archivos en claro son solo para desarrollo local y de que en producción conviene un almacén como AWS Secrets Manager o Google Secret Manager. (`self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling.md`)

## Qué se mide
Rúbrica común. Si conoce `camunda.secrets.*` y no lo confunde con los secretos de conectores, si aplica bien las reglas de FEEL y si ve que el propio worker filtra el token. No se puntúa qué almacenes admite Self-Managed: `secrets.md` y la tabla de `secret-resolution-and-job-activation.md` incluyen el de archivos, pero una nota de esta última dice que solo se pueden configurar AWS y GCP. Tampoco se puntúa en qué momento exacto falla (a): `variables.md` dice que «el despliegue falla al evaluar».
