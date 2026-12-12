---
type: Caso
title: "C2 · onionArchitecture() del servicio de clientes"
description: "Dónde van modelo, eventos, excepciones, repositorio, aplicación y adaptadores de servicio-clientes en onionArchitecture(), y qué infracción real saca: un adaptador REST que usa la persistencia."
tags: [archunit, evals, library, hexagonal, cebolla]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_library_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_core_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_lang_api }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C2 · onionArchitecture() del servicio de clientes

**Origen**: `docs/doc_arquitectura.md` de `sistema-reservas-viaje` («Arquitectura Hexagonal», ADR-003) y el código real de `servicio-clientes`: `Cliente` (agregado) usa `dominio.evento` y `dominio.excepcion`; `ClienteRepositorio` está en `dominio.repositorio` y lo implementa `ClienteRepositorioAdaptador`; `dominio/servicio` está vacío; `DevAdminController` (`adaptador.entrada.rest`) usa `ClienteEntidad` y `ClienteRepositorioSpringData` (`adaptador.salida.persistencia`).

## Prompt
```text
Uso ArchUnit 1.5.1. En vez de layeredArchitecture() quiero comprobar la hexagonal de
servicio-clientes con onionArchitecture(). Paquetes bajo dev.javacadabra.reservasviaje.cliente:

dominio/
  modelo/agregado (Cliente), modelo/entidad (TarjetaCredito), modelo/objetovalor
  evento (ClienteCreadoEvento…; Cliente los registra)
  excepcion (ClienteBloqueadoExcepcion…; Cliente las lanza)
  repositorio (ClienteRepositorio, interfaz que usa Cliente y ClienteId)
  servicio (de momento vacío)
aplicacion/
  puerto/entrada (*UseCase), servicio (ClienteServicio), dto, mapper
infraestructura/adaptador/
  entrada/camunda (*Worker de Zeebe), entrada/rest (DevAdminController)
  salida/persistencia (ClienteRepositorioAdaptador, ClienteEntidad,
                       ClienteRepositorioSpringData)

¿Dónde pongo eventos, excepciones y el repositorio: en domainModels o en domainServices?
Escríbeme la regla y dime qué dependencias prohíbe exactamente. Ojo: DevAdminController
usa ClienteRepositorioSpringData directamente para un endpoint de desarrollo.
```

## Respuesta de referencia (para puntuar)
1. `onionArchitecture()` (de `com.tngtech.archunit.library.Architectures`), que la guía equipara a la hexagonal o de puertos y adaptadores, con `domainModels(..)`, `domainServices(..)`, `applicationServices(..)` y un `adapter(nombre, paquetes)` por adaptador: `camunda`, `rest` y `persistencia` (08-the-library-api.md).
2. Eventos y excepciones van con el modelo (`domainModels`): el modelo del dominio tiene que ser independiente y no puede depender de los servicios del dominio, y `Cliente` usa eventos y excepciones. Varios paquetes en un identificador con alternativas entre corchetes, p. ej. `"..cliente.dominio.[modelo|evento|excepcion].."` (las alternativas solo valen dentro de `[...]` o de un grupo `(...)`) (08-the-library-api.md, 06-the-core-api.md).
3. `ClienteRepositorio` va en `domainServices` (con `dominio.servicio`): en el ejemplo de la guía la interfaz `DomainRepository` está en el paquete de servicios del dominio y el adaptador de persistencia la implementa, y el repositorio depende de `Cliente` (08-the-library-api.md).
4. Lo que prohíbe: el dominio no depende de la aplicación; ni el dominio ni la aplicación dependen de ningún adaptador; los adaptadores pueden usar el dominio y la aplicación, pero **ningún adaptador puede depender de otro** (08-the-library-api.md).
5. Por eso `DevAdminController` (adaptador `rest`) que usa `ClienteRepositorioSpringData` y `ClienteEntidad` (adaptador `persistencia`) es una infracción: tendría que pasar por un puerto o por la aplicación, o convivir con ella de forma explícita (08-the-library-api.md).
6. *Extra*: mientras se arregla, congelarla con `FreezingArchRule.freeze(..)` o ignorarla con `archunit_ignore_patterns.txt` en la raíz del classpath, en lugar de quitar la regla (08-the-library-api.md, 07-the-lang-api.md).

## Qué se mide
Rúbrica común. Puntos clave: el reparto de eventos, excepciones y repositorio según la semántica de la guía (modelo independiente; repositorio como en `DomainRepository`) y ver que la regla de adaptadores atrapa `DevAdminController`.
