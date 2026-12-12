---
type: Caso
title: "C12 · Qué importa exactamente @AnalyzeClasses"
description: "Iteración 2: qué clases importa @AnalyzeClasses según packages, packagesOf, classes, locations, wholeClasspath o nada; ImportOption propias sobre Location; clases que faltan resueltas desde el classpath o como stubs, y sus propiedades en archunit.properties."
tags: [archunit, evals, importacion, clases-que-faltan, iteracion-2]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_core_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_junit_support }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_advanced_configuration }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C12 · Qué importa exactamente @AnalyzeClasses

**Origen**: `servicio-clientes` usa MapStruct (`aplicacion.mapper.ClienteMapper`, `infraestructura.adaptador.salida.persistencia.mapper.ClienteEntidadMapper`), Spring Data (`ClienteRepositorioSpringData`), JPA (`ClienteEntidad`) y el cliente de Camunda en sus workers; la clase de test irá en `cliente.arquitectura`. Hueco de la iteración 1: C1 y C4 tocaron `packagesOf` y `DoNotIncludeJars`, pero no las ubicaciones, las `ImportOption` propias ni qué pasa con las clases de los JAR que no se importan.

## Prompt
```text
Uso ArchUnit 1.5.1 con JUnit 6. Mi test está en
dev.javacadabra.reservasviaje.cliente.arquitectura y es así:

    @AnalyzeClasses(packagesOf = ServicioClientesApplication.class,
                    importOptions = { ImportOption.DoNotIncludeTests.class,
                                      ImportOption.DoNotIncludeJars.class })
    class ArquitecturaHexagonalTest {
        @ArchTest
        static final ArchRule repositorios_spring_data_solo_en_persistencia = classes()
            .that().areAssignableTo(org.springframework.data.repository.Repository.class)
            .should().resideInAPackage("..adaptador.salida.persistencia..");

        @ArchTest
        static final ArchRule entidades_jpa_fuera_del_dominio = noClasses()
            .that().areAnnotatedWith(jakarta.persistence.Entity.class)
            .should().resideInAPackage("..cliente.dominio..");
    }

Dudas:
1. Con DoNotIncludeJars no importo Spring Data ni JPA. ¿Cómo sabe ArchUnit que
   ClienteRepositorioSpringData es un Repository? Para acelerar pensaba poner
   resolveMissingDependenciesFromClassPath=false: ¿qué se rompe? ¿Hay término medio para
   resolver solo dev.javacadabra y org.springframework.data?
2. Quiero dejar fuera los *MapperImpl que genera MapStruct (acaban en target/classes):
   ¿puedo con una ImportOption propia? ¿Qué recibe exactamente?
3. ¿Qué importaría si quito packagesOf? ¿Y con wholeClasspath = true? ¿Puedo sumar
   clases sueltas a los paquetes? Y si quisiera leer las ubicaciones de una anotación
   mía en la clase de test, ¿cómo?
```

## Respuesta de referencia (para puntuar)
1. Sin `packages` ni ubicaciones se importa solo el paquete de la clase de test (`cliente.arquitectura`); `packages` toma nombres, `packagesOf` los paquetes de esas clases (mejor para las refactorizaciones); `classes = {..}` añade clases sueltas y se combina con `packages`, `packagesOf`…, importándose todo lo indicado; `wholeClasspath = true` importa el classpath entero (09-junit-support.md).
2. `locations = MiLocationProvider.class`, con un `LocationProvider` cuyo `get(Class<?> testClass)` devuelve un `Set<Location>` (URLs); puede tener en cuenta la clase de test, por ejemplo para leer una anotación propia (09-junit-support.md).
3. Una `ImportOption` propia implementa `includes(Location location)` y se pasa por tipo en `importOptions`; una `Location` es en esencia una URI del archivo de clase o del JAR (`file:///…/target/classes/some/Thing.class`, `jar:file:///…!/some/Thing.class`), así que se filtra por la ruta (como el `!location.contains("/test/")` de la guía); `DoNotIncludeTests` y `DoNotIncludeJars` son las predefinidas para las configuraciones típicas de Maven o Gradle (06-the-core-api.md, 09-junit-support.md).
4. Las clases que faltan (referencias fuera de lo importado, como `Repository` o `Entity`): por defecto ArchUnit las busca en el classpath y, si las encuentra, las importa, de modo que se conocen sus interfaces y anotaciones. Si no, crea **stubs** con lo que se sabe (nombre completo, método llamado) pero sin superclases, anotaciones ni otros detalles del bytecode; también salen stubs si no encuentra la ubicación de la clase en el classpath (06-the-core-api.md).
5. `resolveMissingDependenciesFromClassPath=false` no resuelve nada del classpath (todo stubs, y reglas como las de `areAssignableTo` o anotaciones pueden quedarse sin ver lo que buscan); el término medio es `classResolver=com.tngtech.archunit.core.importer.resolvers.SelectedClassResolverFromClasspath` con `classResolver.args=dev.javacadabra,org.springframework.data`, que resuelve solo esos paquetes y deja como stubs las demás; también cabe un `ClassResolver` propio (con un constructor público de un `List<String>` si necesita argumentos) (10-advanced-configuration.md).
6. Las iteraciones de resolución: `import.dependencyResolutionProcess.maxIterationsFor…` vale `1` por defecto para tipos de miembros y accesos a tipos y `-1` (sin límite) para supertipos, subclases permitidas, tipos que encierran, anotaciones y firmas genéricas; `0` desactiva la resolución y deja tipos a medias o stubs (una interfaz puede salir como clase, faltar anotaciones), y valores grandes o negativos cuestan mucho rendimiento (10-advanced-configuration.md).
7. *Extra*: las reglas de la Lang API nunca dependen del classpath, pero `reflect()` lanza una excepción si la clase no está en él, y una anotación que no está en el classpath solo se lee sin tipos con `getAnnotationOfType("nombre.completo")` (06-the-core-api.md).

## Qué se mide
Rúbrica común. Puntos clave: qué importa `@AnalyzeClasses` sin nada, que `DoNotIncludeJars` no deja ciegas las reglas porque las clases que faltan se resuelven del classpath, qué se pierde con los stubs y la clave exacta de `SelectedClassResolverFromClasspath` con `classResolver.args`.
