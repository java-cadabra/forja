---
type: Caso
title: "C11 · Slices a medida y la semántica de (*), (**) y .."
description: "Iteración 2: slices de servicio-clientes que no salen de un patrón de paquete (SliceAssignment propio) y lo que encuentran exactamente (*), (**), * y .. con los paquetes reales, incluido el paquete raíz."
tags: [archunit, evals, slices, identificadores-de-paquete, iteracion-2]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_core_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_library_api }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C11 · Slices a medida y la semántica de (*), (**) y ..

**Origen**: los paquetes reales de `servicio-clientes`: los quince workers de Camunda están todos en `cliente.infraestructura.adaptador.entrada.camunda` (`CrearClienteWorker`, `ValidarTarjetaCreditoWorker`, `ConfirmarReservaWorker`…), `ServicioClientesApplication` está en el paquete raíz `cliente` y hay un `infraestructura.configuracion.ZeebeWorkerContextAspect`. Hueco de la iteración 1: C7 trató `(*)` frente a `(**)`, pero no `SliceAssignment` ni los casos límite del emparejamiento.

## Prompt
```text
Uso ArchUnit 1.5.1. En servicio-clientes, bajo dev.javacadabra.reservasviaje.cliente,
tengo los workers de Camunda todos en el mismo paquete
infraestructura.adaptador.entrada.camunda: CrearClienteWorker, ActivarClienteWorker,
ValidarClienteWorker, ActualizarInformacionTarjetaWorker, ValidarTarjetaCreditoWorker,
NotificarTarjetaInvalidaWorker, IniciarReservaWorker, ConfirmarReservaWorker,
FinalizarReservaWorker, NotificarReservaFallidaWorker...

Quiero tratarlos como tres slices por negocio (Cliente, Tarjeta, Reserva, según el nombre
de la clase) y que no dependan unos de otros; el resto del código no me interesa en esa
regla. Probé slices().matching("..camunda.(..)") y me da error, y "..camunda..Tarjeta*" no
encuentra nada.

Además, antes de nada quiero entender qué slices salen de estos patrones con mis paquetes:
  a) slices().matching("..cliente.(*)..")
  b) slices().matching("..cliente.(**)")
  c) slices().matching("..cliente.(**).adaptador..")
¿Dónde caen ServicioClientesApplication (en el paquete raíz cliente) e
infraestructura.configuracion.ZeebeWorkerContextAspect? ¿El .. del principio puede no
encontrar ningún segmento? Escríbeme la regla de los workers.
```

## Respuesta de referencia (para puntuar)
1. Lo que no sale de un patrón se hace con un `SliceAssignment` propio: `getIdentifierOf(JavaClass)` devuelve `SliceIdentifier.of("Tarjeta")`… según `javaClass.getName()` o el nombre simple, y `SliceIdentifier.ignore()` para las clases que no van en ninguna slice; las clases con el mismo `SliceIdentifier` van a la misma slice; `getDescription()` forma parte de la descripción de la regla si falla; se usa con `slices().assignedFrom(asignacion).should().notDependOnEachOther()` (o `beFreeOfCycles()`) (08-the-library-api.md).
2. Por qué fallaron sus intentos: `(..)` no es un grupo de captura válido (es `(**)`), y el identificador de paquete se compara con el **nombre del paquete** de la clase, no con su nombre completo: `..camunda..Tarjeta*` nunca encuentra una clase por su nombre (para eso, predicados como `haveSimpleName(..)` o `haveNameMatching(..)`) (06-the-core-api.md).
3. La semántica exacta: `*` es una secuencia no vacía sin punto, exactamente un segmento; `..` es cualquier secuencia, posiblemente vacía, que puede tener puntos, es decir, cualquier número de segmentos, **incluido cero**; `(*)` es como `*` y captura el segmento; `(**)` es como `..` y captura los segmentos (06-the-core-api.md).
4. a) `..cliente.(*)..` da tres slices, `dominio`, `aplicacion` e `infraestructura` (el grupo captura el primer subpaquete bajo `cliente`, como `com.myapp.(*)..` en el ejemplo resuelto); `ZeebeWorkerContextAspect` cae en `infraestructura`; `ServicioClientesApplication` no está en ninguna, porque `(*)` exige un segmento no vacío tras `cliente` (06-the-core-api.md, 08-the-library-api.md).
5. b) `..cliente.(**)` captura todos los segmentos tras `cliente`: cada subpaquete es su propia slice (`infraestructura.adaptador.entrada.camunda`, `dominio.modelo.agregado`…), como el «checks all subpackages of 'myapp'» de la guía; c) `..cliente.(**).adaptador..` agrupa por lo que hay entre `cliente` y `adaptador`, aquí solo `infraestructura` (una sola slice), como el ejemplo de los paquetes entre `myapp` y `service` (08-the-library-api.md).
6. Las alternativas `[a|b]` solo valen dentro de `[...]` o de un grupo de captura `(...)`, y `()` y `[]` no se anidan; los grupos se leen con `PackageMatcher#match(String)` y `Result#getGroup(int)`, numerados desde 1 en el orden del patrón (06-the-core-api.md).
7. *Extra*: la detección de ciclos se ajusta con `cycles.maxNumberToDetect` (100 por defecto) y `cycles.maxNumberOfDependenciesPerEdge` (20 por defecto, solo afecta a cuántas dependencias se imprimen) en `archunit.properties` (08-the-library-api.md).

## Qué se mide
Rúbrica común. Puntos clave: que `..` admite cero segmentos y `*` / `(*)` no, que el paquete raíz se queda fuera con `(*)`, que el patrón no ve nombres de clase y que `SliceIdentifier.ignore()` deja fuera lo que no interesa. La guía no dice qué identificador sale de un `(**)` que captura cero segmentos: afirmarlo sin fuente no suma.
