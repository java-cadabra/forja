---
type: Caso
title: "C6 · FreezingArchRule en integración continua"
description: "Congelar las infracciones existentes de servicio-clientes y llevarlo a GitHub Actions: dónde va el almacén y si se versiona, allowStoreCreation y allowStoreUpdate, refreeze y los números de línea."
tags: [archunit, evals, library, congelar, ci]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_library_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_advanced_configuration }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C6 · FreezingArchRule en integración continua

**Origen**: `sistema-reservas-viaje` tiene `.github/` (GitHub Actions) y dos infracciones reales en `servicio-clientes`: `Cliente extends AbstractAggregateRoot` (Spring en el dominio) y `DevAdminController` (adaptador REST) que usa `ClienteRepositorioSpringData` (adaptador de persistencia).

## Prompt
```text
Uso ArchUnit 1.5.1 con JUnit 5. En servicio-clientes, al activar las reglas de dominio
sin Spring y de cebolla, salen infracciones que no puedo arreglar ya (Cliente extiende
AbstractAggregateRoot; DevAdminController usa ClienteRepositorioSpringData). Quiero
congelarlas con FreezingArchRule y que GitHub Actions (mvn verify) solo falle por
infracciones nuevas.

- ¿Cómo envuelvo las reglas @ArchTest?
- ¿Dónde se guarda el almacén de infracciones? ¿Lo subo a git o lo ignoro?
- La primera vez, ¿lo genero en local o dejo que lo cree el CI?
- Si alguien mueve el código de Cliente unas líneas, ¿saltará como infracción nueva?
- Si aceptamos conscientemente otra infracción, ¿cómo la meto en el almacén?
Dame el archunit.properties y lo que tengo que poner en el workflow.
```

## Respuesta de referencia (para puntuar)
1. `FreezingArchRule.freeze(regla)` envolviendo la `ArchRule` (`@ArchTest static final ArchRule r = FreezingArchRule.freeze(noClasses()...)`): la primera ejecución guarda todas las infracciones como estado actual, las siguientes solo informan de las nuevas, y las que se arreglan salen solas del almacén (08-the-library-api.md).
2. El almacén predeterminado es de archivos de texto plano, pensado para **versionarlo** y seguir el avance; su ruta se fija con `freeze.store.default.path` en `archunit.properties`, en la raíz del classpath (p. ej. `src/test/resources`) (08-the-library-api.md, 10-advanced-configuration.md).
3. `freeze.store.default.allowStoreCreation` es `false` por defecto y hay que ponerlo a `true` para crear un almacén nuevo; un build de CI no debería crearlo, sino trabajar con el existente. Se crea en local con `-Darchunit.freeze.store.default.allowStoreCreation=true` (cualquier propiedad se sobrescribe con `-Darchunit.<propiedad>`) y se sube a git. `freeze.store.default.allowStoreUpdate` es `true` por defecto y se puede poner a `false` para prohibir que se actualicen las infracciones guardadas (08-the-library-api.md, 10-advanced-configuration.md).
4. Mover código de línea no crea infracciones nuevas: por defecto se ignoran los números de línea (y los números de las clases anónimas y las lambdas); se puede cambiar con un `ViolationLineMatcher` propio (`freeze.lineMatcher`) (08-the-library-api.md).
5. Para aceptar las infracciones actuales: `freeze.refreeze=true` (por defecto `false`) actualiza el almacén con el estado actual y da éxito, como si la regla no estuviera congelada; se usa de forma puntual (también si cambia el formato de las infracciones), no fijo en CI (08-the-library-api.md).
6. *Extra*: el almacén se puede sustituir (p. ej. por una base de datos) con un `ViolationStore` propio: `FreezingArchRule.freeze(rule).persistIn(..)` o `freeze.store=..`, que recibe en `initialize(props)` las propiedades `freeze.store.*` (08-the-library-api.md).

## Qué se mide
Rúbrica común. Puntos clave: `allowStoreCreation` a `false` por defecto (y crearlo en local), almacén versionado, números de línea ignorados y `refreeze` como «como si no estuviera congelada». La guía no da la ruta predeterminada del almacén ni cómo se resuelve una ruta relativa: no resta si la respuesta lo dice bien.
