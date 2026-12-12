---
type: Caso
title: "C3 · @Builder y @Builder.Default con un constructor escrito a mano"
description: "El objeto valor DatosVuelo (servicio-reservas) pone @Builder en la clase y @Builder.Default en campos final, y tiene un constructor privado propio que valida y normaliza."
tags: [lombok, evals, builder]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C3 · @Builder y @Builder.Default con un constructor escrito a mano

**Origen**: `servicio-reservas/…/dominio/modelo/objetovalor/DatosVuelo.java` de `sistema-reservas-viaje`, recortado.

## Prompt
```text
¿Este objeto valor (lombok 1.18.x) hace lo que parece? Quiero que el builder pase siempre por
la validación y que `clase` y `numeroPasajeros` tengan valor por defecto si no se indican.
Explica qué genera lombok aquí y propón la versión correcta.

@ValueObject
@Getter
@Builder
public class DatosVuelo implements Serializable {
    private final String numeroVuelo;
    private final String origen;
    private final String destino;
    @Builder.Default
    private final String clase = "ECONOMICA";
    @Builder.Default
    private final Integer numeroPasajeros = 1;

    private DatosVuelo(String numeroVuelo, String origen, String destino,
                       String clase, Integer numeroPasajeros) {
        validarDatos(numeroVuelo, origen, destino, clase, numeroPasajeros);
        this.numeroVuelo = numeroVuelo.trim().toUpperCase();
        this.origen = origen.trim().toUpperCase();
        this.destino = destino.trim().toUpperCase();
        this.clase = clase.trim().toUpperCase();
        this.numeroPasajeros = numeroPasajeros;
    }
    private void validarDatos(...) { ... }
}
```

## Respuesta de referencia (para puntuar)
1. `@Builder` en la clase equivale a un constructor con todos los argumentos privado del paquete más `@Builder` en él, y la documentación dice que **solo funciona si no hay constructores escritos a mano**; si los hay, `@Builder` va **en el constructor**. En la práctica lombok no genera ese constructor y da por hecho que existe uno con todos los campos en el orden de declaración: aquí encaja y compila, pero por posición, de forma frágil (vale el punto si explica cualquiera de las dos cosas y recomienda moverlo al constructor).
2. Recomendación: mover `@Builder` al constructor privado; así `build()` llama a ese constructor y pasa por `validarDatos`.
3. `@Builder.Default` solo tiene sentido con `@Builder` en la clase; los constructores escritos a mano **no** usan esos valores por defecto. Con `@Builder` en el constructor, los valores por defecto hay que ponerlos en el propio constructor (por ejemplo, si `clase` es null, `"ECONOMICA"`).
4. El inicializador de un campo `@Builder.Default` se mueve a un método estático: no puede usar `this` ni miembros no estáticos (aquí no pasa, pero es el límite).
5. *Extra*: con `toBuilder = true` se puede crear una copia cambiada que vuelva a validar.

## Qué se mide
Rúbrica común. Punto clave: que no dé por bueno que `build()` pasa por la validación con `@Builder` en la clase.
