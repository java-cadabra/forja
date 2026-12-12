---
type: Caso
title: "C7 · Slices del servicio de clientes: (*) frente a (**)"
description: "slices().matching(..) sobre los paquetes reales de servicio-clientes: un segmento con (*) o todos con (**), por qué (..) no vale, beFreeOfCycles frente a notDependOnEachOther entre adaptadores y SliceAssignment."
tags: [archunit, evals, library, slices, ciclos]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_library_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_core_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_what_to_check }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C7 · Slices del servicio de clientes: (*) frente a (**)

**Origen**: los paquetes reales de `servicio-clientes` (`cliente.{dominio,aplicacion,infraestructura}`, con `dominio.modelo.{agregado,entidad,objetovalor}` e `infraestructura.adaptador.{entrada.camunda,entrada.rest,salida.persistencia}`; `ServicioClientesApplication` en el paquete raíz) y la dependencia real de `DevAdminController` (REST) con la persistencia.

## Prompt
```text
Uso ArchUnit 1.5.1. En servicio-clientes (raíz dev.javacadabra.reservasviaje.cliente)
quiero dos reglas de slices:

a) Que no haya ciclos entre dominio, aplicacion e infraestructura. Probé
   slices().matching("..cliente.(..)").should().beFreeOfCycles() y da error con el
   patrón. ¿Uso (*) o (**)? ¿Qué diferencia hay en los slices que salen? ¿Y
   ServicioClientesApplication, que está en el paquete raíz?
b) Que los adaptadores no se usen entre sí: infraestructura/adaptador/entrada/camunda,
   infraestructura/adaptador/entrada/rest e infraestructura/adaptador/salida/persistencia
   (esta última con subpaquetes entidad, repositorio, mapper, adaptador). Aquí no me
   basta con que no haya ciclos.

Escríbeme las dos reglas con su @ArchTest y explícame qué slice sale para cada paquete.
```

## Respuesta de referencia (para puntuar)
1. `(..)` no es un grupo de captura válido; el equivalente que captura es `(**)`. `(*)` captura exactamente un segmento y `(**)`, como `..`, cualquier número de segmentos (06-the-core-api.md).
2. `slices().matching("..cliente.(*)..").should().beFreeOfCycles()` da una slice por el primer paquete tras `cliente`: `dominio`, `aplicacion` e `infraestructura` (sus subpaquetes van a la slice de su primer segmento). Como `(*)` exige un segmento no vacío, las clases del propio paquete `cliente`, como `ServicioClientesApplication`, no entran en ninguna slice (08-the-library-api.md, 06-the-core-api.md).
3. `matching("..cliente.(**)")` comprueba ciclos entre **todos** los subpaquetes: cada paquete completo es una slice (`dominio.modelo.agregado`, `dominio.evento`, `infraestructura.adaptador.entrada.rest`…), no las tres capas (08-the-library-api.md).
4. Para los adaptadores, `notDependOnEachOther()`, no `beFreeOfCycles()`: prohíbe cualquier dependencia entre slices, aunque vaya en un solo sentido. Con `slices().matching("..cliente.infraestructura.adaptador.*.(*)..")` salen `camunda`, `rest` y `persistencia` (con sus subpaquetes), y `DevAdminController` → `ClienteRepositorioSpringData` es una infracción (08-the-library-api.md).
5. Si los paquetes no siguen un patrón, un `SliceAssignment` propio con `slices().assignedFrom(..)`: `getIdentifierOf(JavaClass)` devuelve `SliceIdentifier.of("..")` o `SliceIdentifier.ignore()`, y `getDescription()` sale en el texto de la regla (08-the-library-api.md).
6. *Extra*: la detección de ciclos se limita en `archunit.properties` con `cycles.maxNumberToDetect` (100 por defecto) y `cycles.maxNumberOfDependenciesPerEdge` (20 por defecto, que solo cambia cuántas dependencias se informan: se analizan todas) (08-the-library-api.md).

## Qué se mide
Rúbrica común. Puntos clave: `(..)` no vale, la diferencia entre un segmento y todos los subpaquetes, la clase del paquete raíz que queda fuera y `notDependOnEachOther` frente a ciclos.
