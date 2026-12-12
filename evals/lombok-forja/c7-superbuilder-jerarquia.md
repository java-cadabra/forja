---
type: Caso
title: "C7 · @SuperBuilder en una jerarquía de entidades JPA"
description: "Sacar a una clase base los campos comunes de ReservaVueloEntidad, ReservaHotelEntidad y ReservaCocheEntidad (servicio-reservas) sin perder el builder: qué exige @SuperBuilder en lombok 1.18.48."
tags: [lombok, evals, builder, herencia]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C7 · @SuperBuilder en una jerarquía de entidades JPA

**Origen**: `servicio-reservas/…/persistencia/entidad/ReservaVueloEntidad.java` y `ReservaHotelEntidad.java` de `sistema-reservas-viaje`, recortados. En el proyecto no hay ningún `@SuperBuilder`: el caso es una refactorización propuesta.

## Prompt
```text
Uso lombok 1.18.48 con Spring Boot 4.1 y Hibernate. Estas tres entidades (vuelo, hotel y coche)
repiten los mismos campos de la reserva. Quiero sacarlos a una clase base @MappedSuperclass
y seguir creando las entidades con un builder que incluya también los campos comunes, por ejemplo
ReservaVueloEntidad.builder().reservaId("R1").clienteId("C1").numeroVuelo("IB123").build().
¿Qué anotaciones de lombok pongo en cada clase, qué import, qué restricciones hay y qué pasa
con los constructores que necesita JPA? Escribe la base y una de las subclases.

@Entity
@Table(name = "reserva_vuelo")
@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ReservaVueloEntidad {
    @Id
    @Column(name = "reserva_id", nullable = false, unique = true, length = 100)
    private String reservaId;
    @Column(name = "numero_vuelo", nullable = false, length = 20)
    private String numeroVuelo;
    @Column(name = "aerolinea", nullable = false, length = 100)
    private String aerolinea;
    // origen, destino, fechaSalida, fechaLlegada, clase, numeroPasajeros...
    @Column(name = "precio", nullable = false, precision = 10, scale = 2)
    private BigDecimal precio;
    @Column(name = "codigo_moneda", nullable = false, length = 3)
    private String codigoMoneda;
    @Column(name = "estado", nullable = false, length = 50)
    private String estado;
    @Column(name = "cliente_id", nullable = false, length = 100)
    private String clienteId;
    @Column(name = "observaciones", columnDefinition = "TEXT")
    private String observaciones;
    @Column(name = "codigo_confirmacion", length = 50)
    private String codigoConfirmacion;
    @Column(name = "motivo_cancelacion", columnDefinition = "TEXT")
    private String motivoCancelacion;
}

@Entity
@Table(name = "reserva_hotel")
@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ReservaHotelEntidad {
    @Id
    @Column(name = "reserva_id", nullable = false, unique = true, length = 100)
    private String reservaId;
    @Column(name = "nombre_hotel", nullable = false, length = 200)
    private String nombreHotel;
    // ciudad, direccion, fechaEntrada, fechaSalida, tipoHabitacion...
    // precio, codigoMoneda, estado, clienteId, observaciones, codigoConfirmacion y
    // motivoCancelacion, iguales que en ReservaVueloEntidad
}
```

## Respuesta de referencia (para puntuar)
1. `@Builder` no incluye los campos de la superclase: hace falta `@SuperBuilder`, que solo va en tipos y **exige `@SuperBuilder` en todas las superclases**: en la base y en las tres subclases. Además es **incompatible con `@Builder`**: hay que quitar `@Builder` de las subclases.
2. Desde la **v1.18.48**, `@SuperBuilder` está en el paquete principal: `import lombok.SuperBuilder;`. La de `lombok.experimental` sigue un tiempo como alias y se marcará como obsoleta. Las claves de `lombok.config` cambiaron de nombre (`lombok.superBuilder.flagUsage`). Restan 2 puntos si da `lombok.experimental.SuperBuilder` como el import actual sin matizarlo.
3. Qué genera: un constructor `protected` que recibe el builder y copia sus valores, y dos clases builder por clase (`…Builder` abstracta y `…BuilderImpl` concreta, con muchos genéricos). Por eso `builder().reservaId(…).numeroVuelo(…)` encadena sin casts.
4. Toda la jerarquía tiene que estar de acuerdo: si se quiere `toBuilder = true`, en **todas** las clases. El nombre del builder (`lombok.builder.className`) tiene que ser el mismo en toda la jerarquía. Personalizar el builder a mano obliga a copiar las cabeceras que genera lombok (conviene partir de delombok).
5. Constructores: el de `@SuperBuilder` recibe un builder, no es uno sin argumentos. Para Hibernate hace falta `@NoArgsConstructor` en la base y en las subclases (el de la subclase llama al de la base), por ejemplo con `access = AccessLevel.PROTECTED`. `@AllArgsConstructor` en una subclase solo tendría sus propios campos: sobra.
6. *Extra*: en la base, `@Getter` (o los getters) también; `@Builder.Default` sigue sirviendo con `@SuperBuilder` para valores por defecto como `estado`.

## Qué se mide
Rúbrica común. Puntos clave: el import de la v1.18.48 (la letra pequeña de la versión) y que no deje `@Builder` en ninguna subclase.
