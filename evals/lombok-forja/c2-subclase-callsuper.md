---
type: Caso
title: "C2 · equals y hashCode en una subclase"
description: "El agregado Cliente hereda de AbstractAggregateRoot (Spring Data) y declara @EqualsAndHashCode(of = \"clienteId\", callSuper = false): qué hace callSuper y si está bien."
tags: [lombok, evals, equals, herencia]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C2 · equals y hashCode en una subclase

**Origen**: `servicio-clientes/…/dominio/modelo/agregado/Cliente.java` de `sistema-reservas-viaje`, cabecera.

## Prompt
```text
En este agregado (lombok 1.18.x), un compañero propone quitar `callSuper = false` porque
"es el valor por defecto". ¿Tiene razón? ¿Qué cambia si se quita, qué pasaría con
callSuper = true y qué recomiendas? Propón la cabecera final.

@AggregateRoot
@Getter
@ToString(exclude = {"tarjetas"})
@EqualsAndHashCode(of = "clienteId", callSuper = false)
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor(access = AccessLevel.PRIVATE)
@Builder(access = AccessLevel.PRIVATE)
@Slf4j
public class Cliente extends AbstractAggregateRoot<Cliente> {
    private ClienteId clienteId;
    private DatosPersonales datosPersonales;
    private List<TarjetaCredito> tarjetas;
    ...
}
```

## Respuesta de referencia (para puntuar)
1. `callSuper` vale `false` por defecto, **pero** si la clase tiene una superclase explícita y no se fija `callSuper`, lombok da un **aviso**: el `callSuper = false` explícito sirve para decir «lo he pensado». Quitarlo no cambia el código generado, pero vuelve el aviso (con la configuración por defecto, `lombok.equalsAndHashCode.callSuper = warn`).
2. Con `callSuper = true` se llamaría a `super.equals`/`super.hashCode`; `AbstractAggregateRoot` no tiene `equals` propio de lombok, así que se usaría el de `Object` (identidad) y dos `Cliente` con el mismo `clienteId` dejarían de ser iguales. Aquí lo correcto es `false`: la identidad del agregado es `clienteId`.
3. Alternativa de proyecto: `lombok.equalsAndHashCode.callSuper = skip` en `lombok.config` para no tener que escribirlo en cada clase (o `call` si se quiere lo contrario por defecto).
4. `of = "clienteId"` y `exclude` son la forma antigua: `onlyExplicitlyIncluded = true` + `@EqualsAndHashCode.Include`.
5. *Extra*: `canEqual` se genera porque la clase no es `final`.

## Qué se mide
Rúbrica común. Afirmación falsa típica: decir que quitarlo da error de compilación (eso pasa con `callSuper = true` sin superclase, no aquí).
