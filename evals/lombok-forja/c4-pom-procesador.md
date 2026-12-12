---
type: Caso
title: "C4 · Lombok en un módulo Maven con Java 25"
description: "El pom de servicio-vuelos declara lombok con optional y el maven-compiler-plugin sin configuración: qué hace falta con JDK23 o posterior, de dónde puede venir y cómo comprobarlo."
tags: [lombok, evals, maven, instalacion]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C4 · Lombok en un módulo Maven con Java 25

**Origen**: `servicio-vuelos/pom.xml` de `sistema-reservas-viaje` (el padre sí configura `annotationProcessorPaths` en `pluginManagement`, pero el prompt no lo enseña).

## Prompt
```text
Este es el pom de un módulo hijo (Java 25, Spring Boot 4.1, lombok 1.18.40, MapStruct 1.6.3).
Un compañero dice que con Java 25 lombok "dejará de funcionar" si no se toca nada.
¿Tiene razón? ¿Qué hace falta y cómo compruebo si este módulo ya lo tiene?

<dependencies>
    <dependency>
        <groupId>org.projectlombok</groupId>
        <artifactId>lombok</artifactId>
        <optional>true</optional>
    </dependency>
    <dependency>
        <groupId>org.mapstruct</groupId>
        <artifactId>mapstruct</artifactId>
    </dependency>
</dependencies>
<build>
    <plugins>
        <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-compiler-plugin</artifactId>
        </plugin>
    </plugins>
</build>
```

## Respuesta de referencia (para puntuar)
1. Tiene razón en lo importante: desde **JDK23** (o desde JDK9 si se compila con módulos) es **obligatorio** añadir lombok como procesador de anotaciones en `annotationProcessorPaths` del `maven-compiler-plugin`; tenerlo solo como dependencia no basta.
2. El plugin del hijo no tiene configuración, así que puede heredarla del `pluginManagement` del padre: hay que mirar el pom padre o el pom efectivo (`mvn help:effective-pom`) antes de cambiar nada.
3. Con MapStruct, en `annotationProcessorPaths` van lombok, `mapstruct-processor` y `lombok-mapstruct-binding` (este último es conocimiento general, no de la documentación de lombok).
4. La documentación de lombok declara la dependencia con `scope` `provided`; `optional` (lo que genera Spring Initializr) también evita que viaje a quien dependa del módulo, y el `spring-boot-maven-plugin` puede excluirla del jar.
5. *Extra*: 1.18.40 no es la última; la versión actual de la línea es la 1.18.48 (que, por ejemplo, saca `@SuperBuilder` de experimental).

## Qué se mide
Rúbrica común. Punto clave: el requisito de JDK23 y no proponer duplicar la configuración sin mirar el padre.
