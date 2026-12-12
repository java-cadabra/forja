---
type: Caso
title: "C10 · @Singular en la lista de tarjetas del agregado Cliente"
description: "Pasar la lista de tarjetas de Cliente (servicio-clientes) de @Builder.Default con ArrayList a @Singular: nombres en español, lista inmutable y métodos de negocio que la modifican."
tags: [lombok, evals, builder, singular]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C10 · @Singular en la lista de tarjetas del agregado Cliente

**Origen**: `servicio-clientes/…/dominio/modelo/agregado/Cliente.java` de `sistema-reservas-viaje`, recortado. Hoy no hay ningún `@Singular` en el proyecto: el caso es una refactorización propuesta. Iteración 2.

## Prompt
```text
Uso lombok 1.18.48. En este agregado quiero cambiar @Builder.Default con new ArrayList<>() por
@Singular, para escribir Cliente.builder().tarjeta(t1).tarjeta(t2) en vez de crear la lista a
mano en crear() y reconstruir(). ¿Cómo queda? ¿Qué métodos genera lombok, cómo se llamarán con
nombres en español y qué puede fallar? Escribe la versión nueva.

@Getter
@ToString(exclude = {"tarjetas"})
@EqualsAndHashCode(of = "clienteId", callSuper = false)
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor(access = AccessLevel.PRIVATE)
@Builder(access = AccessLevel.PRIVATE)
public class Cliente extends AbstractAggregateRoot<Cliente> {
    private ClienteId clienteId;
    private EstadoCliente estado;
    @Builder.Default
    private List<TarjetaCredito> tarjetas = new ArrayList<>();
    private LocalDateTime fechaCreacion;

    public static Cliente crear(ClienteId id, TarjetaCredito tarjetaInicial) {
        List<TarjetaCredito> lista = new ArrayList<>();
        lista.add(tarjetaInicial);
        return Cliente.builder().clienteId(id).estado(EstadoCliente.PENDIENTE_VALIDACION)
                .tarjetas(lista).fechaCreacion(LocalDateTime.now()).build();
    }

    public static Cliente reconstruir(ClienteId id, EstadoCliente estado,
                                      List<TarjetaCredito> tarjetas, LocalDateTime fecha) {
        return Cliente.builder().clienteId(id).estado(estado)
                .tarjetas(new ArrayList<>(tarjetas)).fechaCreacion(fecha).build();
    }

    public void agregarTarjeta(TarjetaCredito tarjeta) {
        if (tarjetas.size() >= 3) throw new IllegalStateException("Máximo 3 tarjetas");
        tarjetas.add(tarjeta);
    }

    public void eliminarTarjeta(TarjetaCredito tarjeta) {
        tarjetas.remove(tarjeta);
    }
}
```

## Respuesta de referencia (para puntuar)
1. Con `@Singular` en el campo, el builder no tiene setter de la lista: genera un método que añade **un** elemento, otro que añade **todos** los de una colección y uno que la **vacía** (`clearTarjetas()`). No hay forma de sustituir la lista entera.
2. **Nombres**: lombok supone que el nombre es un plural inglés y lo pasa a singular; si no puede o es ambiguo, da error y hay que indicarlo. Con nombres en español: `@Singular("tarjeta")`, o `lombok.singular.auto = false` en `lombok.config` para exigir siempre el singular explícito (la documentación lo recomienda si el código no está en inglés). Queda `tarjeta(t)`, `tarjetas(coleccion)` y `clearTarjetas()`.
3. **La lista que sale de `build()` es inmutable** (no modificable): `agregarTarjeta` y `eliminarTarjeta` lanzarían `UnsupportedOperationException` con `tarjetas.add`/`remove`. Es el punto clave del caso: o el agregado copia la lista a un `ArrayList` propio (en `build()` no se puede, ver punto 5) o se queda sin `@Singular`.
4. `tarjetas(coleccion)` con `null` lanza `NullPointerException` como `@NonNull`; `@Singular(ignoreNullCollections = true)` la ignora. Añadir después de `build()` no cambia los objetos ya creados.
5. **Letra pequeña**: no se puede escribir a mano parte del código de un nodo `@Singular`; si hace falta controlarlo, mejor no usar `@Singular`. Al quitar `@Builder.Default`, el `@NoArgsConstructor` deja `tarjetas` a `null` (antes usaba el inicializador de `@Builder.Default`).
6. *Extra*: `lombok.singular.useGuava` (usa `ImmutableList` de Guava); `of`/`exclude` de `@ToString` y `@EqualsAndHashCode` se marcarán como obsoletos.

## Qué se mide
Rúbrica común. Puntos clave: la lista inmutable frente a los métodos de negocio que la modifican y el singular con nombres en español.
