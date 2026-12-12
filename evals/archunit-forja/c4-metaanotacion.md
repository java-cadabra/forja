---
type: Caso
title: "C4 · Una metaanotación @AnalyzeClasses para los seis servicios"
description: "@AnalyzeClasses como metaanotación compartida por los seis microservicios, con importOptions sin tests ni JAR, el paquete que se importa cuando no se indica ninguno y cómo funciona la caché."
tags: [archunit, evals, junit, importacion, cache]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_junit_support }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_core_api }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C4 · Una metaanotación @AnalyzeClasses para los seis servicios

**Origen**: el `pom.xml` raíz de `sistema-reservas-viaje` (seis módulos: `servicio-clientes`, `servicio-vuelos`, `servicio-hoteles`, `servicio-alquiler-coches`, `servicio-pagos` y `servicio-reservas`, todos con `archunit-junit5`) y sus paquetes raíz: `dev.javacadabra.reservasviaje.{cliente,vuelo,hotel,coche,pago,reserva}`.

## Prompt
```text
Uso ArchUnit 1.5.1 con JUnit 5 en un multimódulo Maven con seis microservicios; cada uno
tiene su paquete raíz: dev.javacadabra.reservasviaje.cliente, .vuelo, .hotel, .coche,
.pago y .reserva. Ahora cada servicio repite esto en sus tests de arquitectura:

@AnalyzeClasses(packages = "dev.javacadabra.reservasviaje.cliente")
public class ArquitecturaTest { ... }

Quiero una anotación propia, @AnalizarServicio, que pongan los seis servicios, con la
configuración común: que no importe las clases de test ni nada que venga de JAR. Tengo
dudas:
- ¿Cómo se declara para que ArchUnit la reconozca?
- Si cada servicio tiene un paquete raíz distinto, ¿qué pongo en packages?
- En clientes tendré tres clases de test (capas, dominio, nombres). ¿Se importan las
  clases tres veces? En CI el runner va justo de memoria, ¿algo que deba saber?
- ¿Y las reglas, se pueden compartir también entre los seis?
```

## Respuesta de referencia (para puntuar)
1. `@AnalyzeClasses` sirve como metaanotación: una `@interface` con `@Retention(RetentionPolicy.RUNTIME)` y `@AnalyzeClasses(..)` encima; después las clases de test llevan solo `@AnalizarServicio` (09-junit-support.md).
2. `importOptions = {DoNotIncludeTests.class, DoNotIncludeJars.class}`: solo el código de producción y solo el que no viene de JAR; con `ClassFileImporter` son `ImportOption.Predefined.DO_NOT_INCLUDE_TESTS` y `DO_NOT_INCLUDE_JARS` (09-junit-support.md, 06-the-core-api.md).
3. Sin `packages` ni ubicaciones en la metaanotación, `@AnalyzeClasses` importa el paquete de la clase de test anotada: la clase de test tiene que estar en el paquete raíz de cada servicio (`dev.javacadabra.reservasviaje.cliente`), no en un subpaquete como `cliente.arquitectura`, que solo importaría ese subpaquete. Alternativa: un `LocationProvider` propio (`locations = ..`), que recibe la clase de test (09-junit-support.md).
4. La caché guarda las clases por clase de test (las reglas de una misma clase las comparten) y por ubicación: otra clase de test las reutiliza solo si importa **exactamente** la misma combinación de ubicaciones (09-junit-support.md).
5. La caché por ubicación usa referencias blandas (soft references): si el heap se queda corto se liberan y un barrido grande del recolector de basura puede notarse; si ninguna otra clase de test va a reutilizarlas, `cacheMode = CacheMode.PER_CLASS` las descarta al terminar la clase (09-junit-support.md).
6. *Extra*: las reglas se comparten agrupándolas en clases (sin `@AnalyzeClasses`) e incluyéndolas con `@ArchTest static final ArchTests reglas = ArchTests.in(ReglasHexagonales.class)`; la guía lo propone para reutilizar una biblioteca de reglas entre proyectos o módulos (09-junit-support.md).

## Qué se mide
Rúbrica común. Puntos clave: la `@Retention(RUNTIME)`, el paquete de la clase de test como valor por defecto (y la trampa del subpaquete `arquitectura`) y la «misma combinación exacta» de la caché. Cómo publicar la anotación en un módulo Maven compartido no está en la guía: no puntúa ni resta si es correcto.
