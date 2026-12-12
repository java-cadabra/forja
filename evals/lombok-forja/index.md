# Evals de lombok-1

Casos para medir si la skill `lombok-1` mejora las respuestas, con código real de `sistema-reservas-viaje`. Se puntúan con la [rúbrica](rubrica.md); los resultados, en [resultados](resultados.md).

* [C1 · Anotaciones lombok de una entidad JPA](c1-entidad-jpa.md) - Revisar las anotaciones lombok de ClienteEntidad: @Builder con @Builder.Default y constructores, equals/hashCode y toString con of/exclude.
* [C2 · equals y hashCode en una subclase](c2-subclase-callsuper.md) - El agregado Cliente hereda de AbstractAggregateRoot con callSuper = false: qué hace y si está bien.
* [C3 · @Builder y @Builder.Default con un constructor escrito a mano](c3-builder-constructor-propio.md) - DatosVuelo pone @Builder en la clase y tiene un constructor privado que valida.
* [C4 · Lombok en un módulo Maven con Java 25](c4-pom-procesador.md) - Qué hace falta con JDK23 o posterior y cómo comprobar si se hereda del padre.
* [C5 · Un lombok.config para el proyecto](c5-lombok-config.md) - El lombok.config de la raíz, clave a clave.
* [C6 · @StandardException en las excepciones del dominio](c6-standard-exception.md) - En qué excepciones se puede usar y por qué no en las subclases.
* [C7 · @SuperBuilder en una jerarquía de entidades JPA](c7-superbuilder-jerarquia.md) - Sacar los campos comunes de las entidades de reserva a una base sin perder el builder.
* [C8 · Un DTO inmutable con @Builder y @Jacksonized (Jackson 3)](c8-jacksonized-dto.md) - IniciarReservaDTO deserializado por el builder con Spring Boot 4.1.
* [C9 · @Value y un build() escrito a mano en un objeto valor](c9-value-build-propio.md) - DatosPersonales valida en su build(): pasar a @Value y el hueco del constructor del paquete.
* [C10 · @Singular en la lista de tarjetas del agregado Cliente](c10-singular-agregado.md) - Nombres en español, lista inmutable y métodos de negocio que la modifican.
* [C11 · @Qualifier y @Value con @RequiredArgsConstructor en un worker de Camunda](c11-qualifier-requiredargs.md) - copyableAnnotations, onConstructor y el nombre del logger.

C1 y C2 son casos de control (100 % sin skill): no cuentan en la media, solo comprueban que la skill no empeora nada.

C9 a C11 son de la iteración 2: escritos después de la skill, sin que ella los haya visto, y puntuados por un evaluador independiente a ciegas.
