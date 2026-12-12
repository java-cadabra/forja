---
type: Caso
title: "C9 · @Value y un build() escrito a mano en un objeto valor"
description: "DatosPersonales (servicio-clientes) valida en un build() propio del builder y usa @FieldDefaults: si se puede pasar a @Value y qué garantiza la validación."
tags: [lombok, evals, builder, value, experimental]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C9 · @Value y un build() escrito a mano en un objeto valor

**Origen**: `servicio-clientes/…/dominio/modelo/objetovalor/DatosPersonales.java` de `sistema-reservas-viaje`, recortado. Caso de la iteración 2: escrito después de la skill, que no lo ha visto.

## Prompt
```text
Uso lombok 1.18.48. Este objeto valor valida en un build() que escribí yo dentro de la clase
builder. Quiero simplificar las anotaciones: ¿puedo cambiar @Getter, @EqualsAndHashCode,
@ToString y @FieldDefaults por @Value sin romper nada? ¿Es correcto escribir así mi propio
build()? ¿La validación se cumple siempre, también con toBuilder()? Explica qué genera lombok
en cada caso y escribe la versión que recomiendes.

@Getter
@EqualsAndHashCode
@ToString(exclude = {"dni", "telefono"})
@Builder(toBuilder = true)
@FieldDefaults(level = AccessLevel.PRIVATE, makeFinal = true)
public class DatosPersonales implements Serializable {

    private static final Pattern DNI_PATTERN = Pattern.compile("^\\d{8}[A-Z]$");

    String dni;
    String nombre;
    String apellidos;
    String email;
    String telefono;
    LocalDate fechaNacimiento;

    public static class DatosPersonalesBuilder {
        public DatosPersonales build() {
            validarDni(this.dni);
            validarEmail(this.email);
            validarFechaNacimiento(this.fechaNacimiento);
            return new DatosPersonales(dni, nombre, apellidos, email, telefono, fechaNacimiento);
        }
        private void validarDni(String dni) { /* … */ }
        private void validarEmail(String email) { /* … */ }
        private void validarFechaNacimiento(LocalDate fecha) { /* … */ }
    }
}
```

## Respuesta de referencia (para puntuar)
1. Escribir la clase `DatosPersonalesBuilder` con su `build()` es válido: si la clase builder ya existe, lombok inyecta en ella los campos y métodos que faltan y **omite sin avisar** los que ya existen (mirando solo el nombre), así que no genera `build()`. En la clase builder no se puede poner ninguna otra anotación de lombok que genere métodos o constructores.
2. `@Builder` en la clase equivale a `@AllArgsConstructor(access = AccessLevel.PACKAGE)` con `@Builder` en ese constructor: el constructor **no valida** y lo puede llamar cualquier clase del mismo paquete, saltándose la validación. `toBuilder()` crea un builder con los valores de la instancia y termina en el `build()` escrito a mano, así que `toBuilder()…build()` sí valida.
3. `@Value` equivale a `final @ToString @EqualsAndHashCode @AllArgsConstructor @FieldDefaults(makeFinal = true, level = AccessLevel.PRIVATE) @Getter`: sustituye las cuatro anotaciones y además hace la clase **`final`**. Con `@Builder`, gana el constructor del paquete de `@Builder` y `@Value` no genera el suyo. Lo que se escriba a mano no se genera, sin aviso.
4. `@FieldDefaults` es **experimental** (estado *neutral*); `@Value` está en el paquete principal: es una razón para cambiar. `@FieldDefaults` solo toca los campos de instancia; las constantes `static` no entran ni en el constructor ni en `equals`/`toString`.
5. `@ToString(exclude = …)` sigue funcionando, pero `of` y `exclude` se marcarán como obsoletos: mejor `@ToString.Exclude` en `dni` y `telefono`. Con `@Value` hace falta poner `@ToString` explícito solo si se quieren sus opciones; el `@ToString.Exclude` en el campo basta.
6. *Extra*: para cerrar el hueco del punto 2, `@Builder` en un constructor privado escrito a mano que valide (o `@Builder(access = …)`), o validar en el constructor; `@Value(staticConstructor = …)` no aplica con `@Builder`.

## Qué se mide
Rúbrica común. Puntos clave: que lombok respeta el `build()` propio sin avisar, el hueco del constructor del paquete y que `@FieldDefaults` es experimental.
