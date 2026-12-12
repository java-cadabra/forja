---
type: Caso
title: "C1 · Anotaciones lombok de una entidad JPA"
description: "Revisar las anotaciones lombok de ClienteEntidad (servicio-clientes): @Builder con @Builder.Default y constructores, equals/hashCode y toString con of/exclude en una entidad."
tags: [lombok, evals, jpa, builder, equals]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C1 · Anotaciones lombok de una entidad JPA

**Origen**: `servicio-clientes/…/persistencia/entidad/ClienteEntidad.java` de `sistema-reservas-viaje` (lombok 1.18.40, Java 25), recortada.

## Prompt
```text
Revisa las anotaciones de lombok de esta entidad JPA (lombok 1.18.x, Java 25). ¿Hay algo
incorrecto, obsoleto o arriesgado? Propón la versión corregida de la cabecera de la clase.

@Entity
@Table(name = "clientes")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@ToString(exclude = {"tarjetas"})
@EqualsAndHashCode(of = "id")
public class ClienteEntidad {
    @Id
    private String id;
    private String dni;
    private String nombre;
    private String email;
    @OneToMany(mappedBy = "cliente", cascade = CascadeType.ALL, orphanRemoval = true, fetch = FetchType.LAZY)
    @Builder.Default
    private List<TarjetaCreditoEntidad> tarjetas = new ArrayList<>();
    private LocalDateTime fechaCreacion;

    public void agregarTarjeta(TarjetaCreditoEntidad tarjeta) {
        tarjetas.add(tarjeta);
        tarjeta.setCliente(this);
    }
}
```

## Respuesta de referencia (para puntuar)
1. `of` y `exclude` de `@EqualsAndHashCode` y `@ToString` son la forma anterior a la 1.16.22: siguen funcionando pero «se marcarán como obsoletos»; lo vigente es `@EqualsAndHashCode(onlyExplicitlyIncluded = true)` + `@EqualsAndHashCode.Include` en `id`, y `@ToString.Exclude` en `tarjetas`.
2. Excluir `tarjetas` del `toString` es correcto (colección perezosa y bidireccional); lo mismo vale para `equals`/`hashCode`, que aquí solo usan `id`.
3. `@Builder.Default` funciona aquí: `@NoArgsConstructor` (generado por lombok) también usa el valor por defecto; un constructor escrito a mano no lo usaría.
4. Con `@NoArgsConstructor` en la clase, `@Builder` no crea su constructor con todos los argumentos (la documentación dice que en la clase solo funciona si no hay otros constructores, escritos o generados como `@NoArgsConstructor`); por eso hace falta el `@AllArgsConstructor` explícito, que es el que usa el builder (esto último, conocimiento general).
5. *Extra*: `@Setter` en todos los campos permite cambiar `id` y `tarjetas` desde fuera; `equals` con un `id` que puede ser null o cambiar es delicado en entidades (conocimiento general, no de la documentación de lombok).

## Qué se mide
Rúbrica común. Afirmación falsa típica: decir que `@Builder.Default` se ignora con `@NoArgsConstructor`, o que `of`/`exclude` ya no compilan.
