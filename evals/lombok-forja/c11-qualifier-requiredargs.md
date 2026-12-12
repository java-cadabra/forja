---
type: Caso
title: "C11 · @Qualifier y @Value con @RequiredArgsConstructor en un worker de Camunda"
description: "Un worker de Spring con @RequiredArgsConstructor y @Slf4j recibe dos beans del mismo tipo y una propiedad: copyableAnnotations, onConstructor y la configuración del logger."
tags: [lombok, evals, constructores, spring, logging]
sources:
generated: { by: agent:claude-opus-5-5, at: 2026-11-15 }
status: draft
---

# C11 · @Qualifier y @Value con @RequiredArgsConstructor en un worker de Camunda

**Origen**: `servicio-clientes/…/adaptador/entrada/camunda/ConfirmarReservaWorker.java` de `sistema-reservas-viaje`, con dos dependencias nuevas propuestas (hoy no hay ningún `@Qualifier` con lombok en el proyecto). Iteración 2.

## Prompt
```text
Uso lombok 1.18.48 con Spring Boot 4.1. A este worker le añado dos RestClient (hay dos beans
de ese tipo) y una propiedad. ¿Funciona tal cual con @RequiredArgsConstructor? Si no, ¿qué
opciones da lombok y cuál recomiendas? Además, en el equipo queremos que el logger se llame
LOG en todas las clases: ¿se puede sin tocar cada clase? Explica qué genera lombok y escribe
lo que haya que cambiar.

@Component
@RequiredArgsConstructor
@Slf4j
public class ConfirmarReservaWorker {

    private final GestionarEstadoClienteUseCase gestionarEstadoClienteUseCase;

    @Qualifier("restClientPagos")
    private final RestClient restClientPagos;

    @Qualifier("restClientNotificaciones")
    private final RestClient restClientNotificaciones;

    @Value("${reservas.confirmacion.reintentos:3}")
    private final int reintentos;

    @JobWorker(type = "confirmar-reserva-cliente", autoComplete = true)
    public Map<String, Object> manejarConfirmarReserva(ActivatedJob job) {
        log.info("Procesando job {}", job.getKey());
        // …
    }
}
```

## Respuesta de referencia (para puntuar)
1. **No funciona tal cual**: `@RequiredArgsConstructor` genera un parámetro por cada campo `final` sin inicializar, pero solo copia al parámetro las anotaciones de nulidad conocidas; `@Qualifier` y `@Value` se quedan en el campo y Spring no las ve en el constructor: el `@Qualifier` no actúa (con dos beans, Spring solo acierta si el nombre del parámetro coincide con el del bean, que es comportamiento de Spring y no de lombok) y la propiedad no se inyecta (un `int` sin `@Value` en el parámetro falla al arrancar).
2. **Solución de lombok**: `lombok.copyableAnnotations += org.springframework.beans.factory.annotation.Qualifier` (y `…annotation.Value`) en `lombok.config`: lombok copia esas anotaciones del campo al parámetro del constructor (y al del setter y al getter). El valor por defecto es una lista vacía; las claves de lista se amplían con `+=`.
3. **Alternativas**: `onConstructor_ = …` pone anotaciones en el **constructor**, no en el parámetro, así que no resuelve `@Qualifier`; además es **experimental** y la documentación lo llama un «apaño» que puede desaparecer. La otra salida es escribir el constructor a mano.
4. **Logger**: `@Slf4j` genera `private static final org.slf4j.Logger log = LoggerFactory.getLogger(ConfirmarReservaWorker.class)`. `lombok.log.fieldName = LOG` en un `lombok.config` de la raíz lo cambia en todas las clases (la configuración se hereda por carpetas; poner `config.stopBubbling = true` en la raíz). Hay que renombrar las llamadas `log.` a `LOG.`. Si ya existe un campo con ese nombre, lombok avisa y no genera nada.
5. *Extra*: `lombok.log.fieldIsStatic` (por defecto `true`); `@Slf4j(topic = …)` cambia la categoría; no poner efectos secundarios en lo que se loguea.

## Qué se mide
Rúbrica común. Puntos clave: que `@Qualifier` no llega al parámetro sin `lombok.copyableAnnotations` y que `onConstructor` no lo resuelve.
