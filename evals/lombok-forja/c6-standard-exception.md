---
type: Caso
title: "C6 · @StandardException en las excepciones del dominio"
description: "¿Se pueden simplificar ClienteDominioExcepcion y sus subclases con @StandardException? La clase base no tiene constructor sin argumentos y las subclases construyen su propio mensaje."
tags: [lombok, evals, excepciones, experimental]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C6 · @StandardException en las excepciones del dominio

**Origen**: `servicio-clientes/…/dominio/excepcion/` de `sistema-reservas-viaje`.

## Prompt
```text
¿Puedo usar @StandardException de lombok (1.18.x) para quitar el boilerplate de estas
excepciones? ¿En cuáles sí y en cuáles no, y por qué? Propón el código.

public class ClienteDominioExcepcion extends RuntimeException {
    public ClienteDominioExcepcion(String mensaje) { super(mensaje); }
    public ClienteDominioExcepcion(String mensaje, Throwable causa) { super(mensaje, causa); }
}

public class ClienteNoEncontradoExcepcion extends ClienteDominioExcepcion {
    public ClienteNoEncontradoExcepcion(String clienteId) {
        super(String.format("El cliente con ID %s no fue encontrado", clienteId));
    }
    public ClienteNoEncontradoExcepcion(String criterio, String valor) {
        super(String.format("El cliente con %s '%s' no fue encontrado", criterio, valor));
    }
}
```

## Respuesta de referencia (para puntuar)
1. `@StandardException` es **experimental** (`lombok.experimental`).
2. En `ClienteDominioExcepcion` sí: hereda de `RuntimeException`, que tiene los constructores necesarios; genera los cuatro (sin argumentos, mensaje, causa, mensaje y causa) y no genera los que ya estén escritos.
3. En las subclases **no** tal como está: `@StandardException` exige que la clase padre tenga constructor **sin argumentos** y `(String message)`; `ClienteDominioExcepcion` no tiene el sin argumentos (a menos que se le ponga `@StandardException`, que lo genera). Además, las subclases construyen un mensaje propio con sus parámetros, que lombok no puede generar.
4. Diferencias de comportamiento: el constructor con solo la causa **no copia el mensaje** de la causa (al contrario que `super(cause)`), y una causa null explícita se puede cambiar después con `initCause`.
5. *Extra*: con `@StandardException` en la base, las subclases podrían usarla también si no necesitan mensaje propio.

## Qué se mide
Rúbrica común. Punto clave: el requisito del constructor sin argumentos en la clase padre.
