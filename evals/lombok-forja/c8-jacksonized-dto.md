---
type: Caso
title: "C8 · Un DTO inmutable con @Builder y @Jacksonized (Jackson 3)"
description: "Pasar IniciarReservaDTO (servicio-reservas) de @Data con constructores a un DTO inmutable que Jackson deserialice por el builder, con Spring Boot 4.1 y Jackson 3."
tags: [lombok, evals, builder, jackson, experimental]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C8 · Un DTO inmutable con @Builder y @Jacksonized (Jackson 3)

**Origen**: `servicio-reservas/…/aplicacion/dto/entrada/IniciarReservaDTO.java` de `sistema-reservas-viaje`, recortado. Hoy no hay ningún `@Jacksonized` en el proyecto: el caso es una refactorización propuesta.

## Prompt
```text
Uso lombok 1.18.48 con Spring Boot 4.1, que trae Jackson 3. Este DTO entra por un controlador REST
(@RequestBody @Valid). Quiero que sea inmutable: sin setters, campos final, y que Jackson lo
construya con el builder de lombok en vez de con el constructor vacío y los setters.
¿Cómo lo hago con lombok? Explica qué genera, qué hay que configurar y qué puede fallar,
y escribe la versión nueva.

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class IniciarReservaDTO {
    @NotBlank
    private String clienteId;
    private String origen;
    @NotBlank
    private String destino;
    @NotBlank
    private String fechaInicio;
    @NotBlank
    private String fechaFin;
    @Min(1)
    @Max(10)
    private int numeroPasajeros;
    @NotBlank
    private String emailContacto;
    @NotBlank
    private String telefonoContacto;
}
```

## Respuesta de referencia (para puntuar)
1. `@Jacksonized` junto a `@Builder` (o a `@SuperBuilder`) hace que Jackson deserialice con el builder: pone `@JsonDeserialize(builder = IniciarReservaDTO.IniciarReservaDTOBuilder.class)` en la clase y `@JsonPOJOBuilder(withPrefix = "")` en el builder (o el `setterPrefix` configurado). Así no hacen falta el constructor vacío ni los setters. No cambia el comportamiento del builder.
2. Es **experimental**, existe desde la **v1.18.14** y solo tiene efecto donde también hay `@Builder` o `@SuperBuilder` (si no, da un aviso). Si la clase ya tiene un `@JsonDeserialize`, da error.
3. **Jackson 3**: desde la **v1.18.44**, `lombok.jacksonized.jacksonVersion` elige qué anotaciones genera. **Sin la clave, genera las de Jackson 2 y avisa**: con Spring Boot 4 hay que fijarla a 3 en `lombok.config` (o a las dos mientras se migra). Es el punto clave del caso.
4. Copia al builder las anotaciones de configuración de Jackson de la clase (como `@JsonIgnoreProperties`), porque Jackson solo las mira en el builder al deserializar.
5. Para la inmutabilidad, `@Value` (campos `private final`, clase `final`, sin setters) o `@Getter` con campos `final`. Hay que quitar `@Data` y `@NoArgsConstructor`, porque con campos `final` da error salvo con `force = true`. Con `@Value` y `@Builder`, gana el constructor privado del paquete de `@Builder` y `@Value` no genera el suyo. `@Builder` en la clase no funciona si hay otros constructores, escritos a mano o generados por otra anotación: el `@AllArgsConstructor` sobra.
6. *Extra*: las anotaciones de Bean Validation siguen en los campos y `@Valid` las comprueba después de construir el objeto; `lombok.jacksonized.flagUsage` sirve para vigilar el uso de una experimental.

## Qué se mide
Rúbrica común. Puntos clave: la clave `jacksonVersion` (sin ella, con Jackson 3 las anotaciones generadas no sirven) y que se diga que es experimental.
