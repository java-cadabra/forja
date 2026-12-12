---
type: Caso
title: "C3 · El dominio sin Spring ni JPA, con because() y as()"
description: "Una regla noClasses() que prohíbe Spring y JPA en el dominio de servicio-clientes: identificadores exactos frente a ..., nombres de clase que no son paquetes, because() frente a as(), el mensaje de fallo y la infracción real de Cliente."
tags: [archunit, evals, lang, dominio, texto-de-la-regla]
sources:
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_core_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_lang_api }
  - { resource: https://www.archunit.org/userguide/html/000_Index.html#_the_library_api }
generated: { by: agent:claude-opus-5-5, at: 2026-12-12 }
status: draft
---

# C3 · El dominio sin Spring ni JPA, con because() y as()

**Origen**: `docs/doc_arquitectura.md` de `sistema-reservas-viaje` («Capa de Dominio»: sin dependencias de frameworks, testeable sin infraestructura; ADR-005, jMolecules para DDD) y el código real: `Cliente` (`cliente.dominio.modelo.agregado`) hace `extends AbstractAggregateRoot<Cliente>`, de `org.springframework.data.domain`.

## Prompt
```text
Uso ArchUnit 1.5.1. En servicio-clientes el dominio tiene que quedar libre de Spring y de
JPA (usamos jMolecules para las anotaciones DDD). He escrito esto:

@ArchTest
static final ArchRule dominioSinFrameworks = noClasses()
    .that().resideInAPackage("..cliente.dominio..")
    .should().dependOnClassesThat()
    .resideInAnyPackage("org.springframework", "jakarta.persistence");

Pasa en verde, pero sé que Cliente extiende AbstractAggregateRoot de Spring Data, así que
algo no cuadra. También probé a prohibir esa clase con
resideInAPackage("..AbstractAggregateRoot") y tampoco salta.

1. ¿Qué está mal?
2. Quiero que quien vea el fallo sepa por qué existe la regla. ¿Uso because() o as()?
   ¿Qué diferencia hay y qué texto saldrá en el mensaje de error?
3. Cliente no lo puedo cambiar esta semana. ¿Cómo convivo con esa infracción sin quitar
   la regla?
```

## Respuesta de referencia (para puntuar)
1. Un identificador sin `..` es una coincidencia exacta: `"org.springframework"` solo coincide con ese paquete, no con `org.springframework.data.domain`. Hay que escribir `"org.springframework.."` y `"jakarta.persistence.."`, que coinciden con el propio paquete y con todos sus subpaquetes (06-the-core-api.md).
2. `"..AbstractAggregateRoot"` no coincide nunca: el identificador se compara con el nombre del paquete de la clase, no con su nombre; para una clase concreta, un predicado de nombre como `haveSimpleName("AbstractAggregateRoot")` o `haveNameMatching(".*AbstractAggregateRoot")` (06-the-core-api.md).
3. `because("..")` documenta el motivo de la regla y es la buena práctica en reglas que no son de cultura general; `as("..")` sobrescribe por completo la descripción de la regla, y está pensado para cuando el texto generado no transmite la intención, por ejemplo al unir varios predicados o condiciones (07-the-lang-api.md).
4. El fallo es un `AssertionError` con la forma `Architecture Violation [Priority: MEDIUM] - Rule '…' was violated (n times):`, con el texto completo de la regla (el generado o el de `as(..)`) y cada infracción con su clase y su línea (07-the-lang-api.md).
5. Para convivir con la infracción de `Cliente`: `archunit_ignore_patterns.txt` en la **raíz del classpath**, una expresión regular por línea con los puntos escapados (`.*dev\.javacadabra\.reservasviaje\.cliente\.dominio\.modelo\.agregado\.Cliente.*`), comentarios con `#`; ojo, ignora cualquier infracción que mencione esa clase en todas las reglas. Alternativas: ajustar el `that(..)` o congelar la regla con `FreezingArchRule` (07-the-lang-api.md, 08-the-library-api.md).
6. *Extra*: `ArchRuleDefinition.priority(Priority.HIGH)` cambia la prioridad que sale en el mensaje (por defecto `MEDIUM`) (07-the-lang-api.md).

## Qué se mide
Rúbrica común. Puntos clave: el identificador exacto sin `..` (la causa de que la regla pase en verde), que los identificadores no casan con nombres de clase y la diferencia entre `because` y `as`. Si la respuesta dice cómo se combinan `because` y `as` en una misma regla, la guía no lo cuenta: no resta si es cierto.
