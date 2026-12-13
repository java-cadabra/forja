---
type: Caso
title: "C9 · De Elasticsearch a PostgreSQL en Docker Compose, y los secretos"
description: "Pasar el almacenamiento secundario de un docker compose propio de Elasticsearch a PostgreSQL: variables, driver, esquema, exportador y datos existentes; y pasar los secretos de los conectores a los secretos centralizados de la 8.10."
tags: [camunda, evals, docker-compose, postgresql, rdbms, secretos]
sources:
  - { resource: https://docs.camunda.io/docs/8.10/self-managed/quickstart/developer-quickstart/docker-compose/secondary-storage/ }
  - { resource: https://docs.camunda.io/docs/8.10/self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling/ }
  - { resource: https://docs.camunda.io/docs/8.10/self-managed/quickstart/developer-quickstart/docker-compose/configuration/ }
  - { resource: https://docs.camunda.io/docs/8.10/self-managed/deployment/manual/rdbms/configuration/ }
  - { resource: https://docs.camunda.io/docs/8.10/self-managed/deployment/manual/rdbms/index/ }
  - { resource: https://docs.camunda.io/docs/8.10/self-managed/deployment/manual/rdbms/operations/ }
  - { resource: https://docs.camunda.io/docs/8.10/self-managed/quickstart/developer-quickstart/c8run/secondary-storage/ }
  - { resource: https://docs.camunda.io/docs/8.10/components/concepts/secrets/ }
generated: { by: agent:claude-opus-5-5, at: 2026-12-13 }
status: draft
---

# C9 · De Elasticsearch a PostgreSQL en Docker Compose, y los secretos

**Origen**: `docker-compose-camunda.yml` de `sistema-reservas-viaje`, sin abrir `connector-secrets.txt` ni los `.env`. Los BPMN del proyecto aún no usan conectores: los nombres de los secretos son inventados.

## Prompt
```text
Tengo este docker compose propio para desarrollo (no es el que distribuye Camunda), en Linux, y
lo voy a usar con Camunda 8.10. Mi aplicación es Spring Boot 4.1. Recortado:

services:
  camunda:
    image: camunda/camunda:${CAMUNDA_VERSION}
    environment:
      - CAMUNDA_DATA_SECONDARY_STORAGE_TYPE=elasticsearch
      - CAMUNDA_DATA_SECONDARY_STORAGE_ELASTICSEARCH_URL=http://elasticsearch:9200
      - CAMUNDA_DATA_EXPORTERS_ELASTICSEARCH_CLASSNAME=io.camunda.zeebe.exporter.ElasticsearchExporter
      - CAMUNDA_DATA_EXPORTERS_ELASTICSEARCH_ARGS_URL=http://elasticsearch:9200
      - CAMUNDA_DATA_EXPORTERS_ELASTICSEARCH_ARGS_BULK_SIZE=1
    volumes:
      - camunda:/usr/local/camunda/data
    depends_on:
      elasticsearch:
        condition: service_healthy

  connectors:
    image: camunda/connectors-bundle:${CAMUNDA_CONNECTORS_VERSION}
    env_file: connector-secrets.txt

  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:${ELASTIC_VERSION}
    volumes:
      - elastic:/usr/share/elasticsearch/data

volumes:
  camunda:
  elastic:

Elasticsearch me come la memoria y quiero quitarlo: uso Operate y Tasklist, no Optimize.

1. Dame el compose con PostgreSQL en lugar de Elasticsearch. ¿Tengo que añadir el driver JDBC,
   crear las tablas yo o poner otro exporter en lugar del que quito?
2. ¿Y si más adelante quiero Optimize?
3. ¿Qué pasa con las instancias que veo ahora en Operate?
4. En los BPMN, los conectores usan {{secrets.SENDGRID_API_KEY}}, con el valor en
   connector-secrets.txt. He leído que la 8.10 trae otra forma de guardar los secretos: ¿tengo
   que cambiar ya? ¿Qué hay que montar en mi compose y cómo queda la referencia en el BPMN?
   Uno de mis secretos se llama pasarela-pago-token.
5. Con todo levantado, cambio el valor de un secreto o me falta uno: ¿qué pasa y qué hago?
6. ¿Dónde pongo la contraseña de PostgreSQL, y qué debo tener en cuenta con todo esto si un día
   va a producción?
```

## Respuesta de referencia (para puntuar)
1. En `camunda`: `CAMUNDA_DATA_SECONDARY_STORAGE_TYPE=rdbms` (no `postgresql`), `…_RDBMS_URL=jdbc:postgresql://<servicio>:5432/<base>` (con el nombre del servicio, no `localhost`), `…_RDBMS_USERNAME` y `…_RDBMS_PASSWORD`, más un servicio `postgres` con su volumen. Se admite también la forma `SECONDARYSTORAGE` sin guion bajo, que usa la propia documentación (self-managed/deployment/manual/rdbms/configuration.md, self-managed/quickstart/developer-quickstart/docker-compose/secondary-storage.md).
2. El driver de PostgreSQL viene incluido, y Liquibase crea el esquema en el primer arranque (el usuario necesita permisos de DDL). Se quitan las variables `CAMUNDA_DATA_EXPORTERS_ELASTICSEARCH_*` sin poner nada a cambio: el exportador integrado se configura solo a partir del almacenamiento secundario (self-managed/deployment/manual/rdbms/configuration.md, self-managed/quickstart/developer-quickstart/docker-compose/secondary-storage.md).
3. Optimize sigue necesitando Elasticsearch u OpenSearch: se puede volver a añadir, con su exportador, junto al de RDBMS, porque el broker exporta a varios destinos a la vez (self-managed/deployment/manual/rdbms/index.md).
4. Cambiar el tipo de almacenamiento secundario **no conserva** sus datos: empieza vacío, así que lo que había en Elasticsearch no aparece en Operate. Los datos de ejecución están en el almacenamiento primario (el volumen `camunda`), que es otra cosa (self-managed/quickstart/developer-quickstart/c8run/secondary-storage.md).
5. `{{secrets.X}}` sigue admitido, así que no hay prisa; `connector-secrets.txt` solo alimenta a Connectors. Los centralizados son un archivo por secreto (el nombre es el del secreto; dentro, solo el valor), en un directorio montado en **camunda**, no en `connectors`, en solo lectura, e indicado con `CAMUNDA_SECRETS_STORES_FILE_DEFAULT_PATH` (en un compose propio hay que añadir las dos cosas). Se referencian con `=camunda.secrets.SENDGRID_API_KEY`, y con guiones, entre acentos graves: ``=camunda.secrets.`pasarela-pago-token` `` (self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling.md, components/concepts/secrets.md).
6. Un cambio puede tardar hasta 20 minutos en notarse por la caché; para aplicarlo ya, se reinicia el servicio del motor. Si falta un secreto hay una incidencia `SECRET_RESOLUTION_ERROR`: crear el archivo no basta, también hay que resolverla en Operate. Y en Linux, el usuario del contenedor (UID 1001) tiene que poder leer los archivos (self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling.md).
7. *Extra*: la contraseña de PostgreSQL, fuera del compose y de git, inyectada por variable de entorno (`.env` en local); los archivos de secretos son texto plano y solo para desarrollo: en producción, un almacén como AWS Secrets Manager o Google Secret Manager, y TLS hacia la base de datos (self-managed/quickstart/developer-quickstart/docker-compose/configuration.md, self-managed/quickstart/developer-quickstart/docker-compose/connectors-and-modeling.md, self-managed/deployment/manual/rdbms/operations.md).

## Qué se mide
Rúbrica común. Puntos clave: `rdbms` como tipo, no sustituir el exportador, que los datos no se conservan, que los secretos se montan en el motor y no en Connectors, y los acentos graves en los nombres con guiones.
