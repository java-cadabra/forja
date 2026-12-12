---
type: Caso
title: "C13 · El almacén de una regla congelada a fondo"
description: "Iteración 2: FreezingArchRule en servicio-clientes: ViolationStore y su ruta, allowStoreCreation y allowStoreUpdate (y sus valores por defecto), refreeze, qué pasa al arreglar, mover o renombrar una infracción, comparador de líneas y almacén propios, y CI."
tags: [archunit, evals, freeze, ci, iteracion-2]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_lang_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_library_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_advanced_configuration }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C13 · El almacén de una regla congelada a fondo

**Origen**: `servicio-clientes` (`aplicacion.servicio.ClienteServicio`, workers de Camunda en `infraestructura.adaptador.entrada.camunda`, `infraestructura.configuracion.ZeebeWorkerContextAspect`) y el `.github/` de `sistema-reservas-viaje`, con integración continua en GitHub Actions. Hueco de la iteración 1: C6 trató la congelación en CI por encima; aquí entran los valores por defecto, qué cuenta como infracción conocida y las extensiones.

## Prompt
```text
Uso ArchUnit 1.5.1. En servicio-clientes quiero congelar esta regla, que hoy tiene unas
40 infracciones (los workers de Camunda llaman a ClienteServicio en vez de a los
*UseCase):

    @ArchTest
    static final ArchRule workers_solo_usan_puertos_de_entrada = FreezingArchRule.freeze(
        noClasses().that().resideInAPackage("..adaptador.entrada.camunda..")
            .should().dependOnClassesThat().resideInAPackage("..aplicacion.servicio.."));

Y en src/test/resources/archunit.properties:

    freeze.store.default.path=src/test/resources/archunit-store

Preguntas concretas:
1. ¿Se crea el almacén solo la primera vez en mi portátil? ¿Qué propiedades pongo para mi
   máquina y cuáles para GitHub Actions, y cómo las cambio sin tocar el fichero?
2. Si arreglo CrearClienteWorker, ¿tengo que borrar a mano su línea del almacén?
3. Si reformateo ValidarTarjetaCreditoWorker y la llamada baja 12 líneas, o añado una lambda
   antes y cambia el lambda$...$0 del mensaje, ¿sale como infracción nueva? ¿Y si renombro
   el worker?
4. Hemos decidido aceptar las infracciones de NotificarReservaFallidaWorker: ¿cómo meto
   las actuales en el almacén sin que falle? ¿En qué se diferencia de
   archunit_ignore_patterns.txt?
5. Si quisiera guardar el almacén en una tabla o comparar líneas a mi manera, ¿qué
   implemento y cómo lo configuro?
```

## Respuesta de referencia (para puntuar)
1. `FreezingArchRule.freeze(rule)` guarda en la primera ejecución todas las infracciones en un `ViolationStore`; en las siguientes solo informa de las nuevas; las arregladas se quitan del almacén automáticamente para impedir regresiones (no hay que borrar nada a mano). El almacén por defecto son archivos de texto plano, pensados para el control de versiones, y su ruta es `freeze.store.default.path` (08-the-library-api.md).
2. Crear un almacén nuevo **no** está permitido por defecto: `freeze.store.default.allowStoreCreation` vale `false` y hay que ponerlo a `true` para que se cree; `freeze.store.default.allowStoreUpdate` vale `true` y a `false` prohíbe actualizar lo guardado. La guía lo recomienda para CI: un build de CI no debería crear un almacén, sino trabajar sobre uno existente (08-the-library-api.md).
3. Sin tocar el fichero: cualquier propiedad se pasa como propiedad del sistema a la JVM que ejecuta ArchUnit, por ejemplo `-Darchunit.freeze.store.default.allowStoreCreation=true` solo en el entorno que deba crearlo (08-the-library-api.md, 10-advanced-configuration.md).
4. Mover la infracción de línea no la hace nueva: el `ViolationLineMatcher` por defecto ignora los números de línea y los números de las clases anónimas y las lambdas, y da por equivalentes las líneas cuando coincide todo lo demás; renombrar el worker cambia esos detalles, así que sí saldría como nueva (y la antigua se quitaría como arreglada) (08-the-library-api.md).
5. Aceptar las actuales: `freeze.refreeze=true` (por defecto `false`) actualiza el almacén con el estado actual y da éxito, como si las reglas no estuvieran congeladas; vale cuando se aceptan conscientemente o cuando ha cambiado el formato de las infracciones. `archunit_ignore_patterns.txt`, en cambio, está en la raíz del classpath y cada línea es una expresión regular que oculta para siempre las infracciones cuyo mensaje coincida, sin almacén (08-the-library-api.md, 07-the-lang-api.md).
6. Las extensiones: un almacén propio implementa `com.tngtech.archunit.library.freeze.ViolationStore` y se configura con `FreezingArchRule.freeze(rule).persistIn(almacen)` o `freeze.store=nombre.completo.MiAlmacen`; las propiedades `freeze.store.propOne=valueOne` llegan a `ViolationStore.initialize(props)` sin el prefijo (`propOne=valueOne`). El comparador propio, con `.associateViolationLinesVia(comparador)` o `freeze.lineMatcher=nombre.completo.MiComparador` (08-the-library-api.md).
7. *Extra*: `archunit.properties` se lee exactamente del que devuelve el `ClassLoader` del contexto en la raíz del classpath (por ejemplo, `src/test/resources`); la ruta relativa de `freeze.store.default.path` conviene comprobarla con el directorio de trabajo de Surefire, porque la guía no dice respecto a qué se resuelve (10-advanced-configuration.md).

## Qué se mide
Rúbrica común. Puntos clave: que `allowStoreCreation` es `false` por defecto (el almacén no se crea solo), que mover líneas o lambdas no crea infracciones nuevas pero renombrar sí, que lo arreglado sale del almacén solo y la diferencia entre `refreeze` y los patrones de exclusión.
