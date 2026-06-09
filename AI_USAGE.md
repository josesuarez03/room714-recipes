# Uso de IA durante el desarrollo

Utilicé IA como herramienta de consulta, revisión de código y apoyo durante el
debugging. No delegué en ella la resolución completa del ejercicio: fui
implementando los componentes, compartiendo fragmentos concretos cuando
necesitaba contrastar una decisión o localizar un problema.

## Cómo trabajé

Primero analicé el alcance y decidí utilizar Python, SQLAlchemy y SQLite. Mi
objetivo era construir una solución sencilla de ejecutar, pero con un modelo de
datos que pudiera evolucionar hacia el recomendador descrito en el enunciado.

Después diseñé e implementé progresivamente los modelos, schemas, cliente HTTP,
transformador, repositorio, orquestador y CLI. Durante ese proceso utilicé IA
principalmente para:

- Comparar decisiones antes de implementarlas.
- Pedir explicaciones sobre conceptos de SQLAlchemy y transacciones.
- Revisar fragmentos que ya había escrito.
- Detectar errores de integración entre capas.
- Contrastar que el README describiera el comportamiento real.

En algunos puntos pedí una propuesta corregida completa para un componente,
especialmente durante la revisión del repositorio y el transformador. Antes de
incorporarla comprobé cómo encajaba con mis modelos, schemas y flujo de
transacciones, y realicé los ajustes necesarios.

## Decisiones que tomé

- Elegí SQLite en lugar de PostgreSQL porque el ejercicio debía ser
  autocontenido y resolverse en pocas horas.
- Utilicé SQLAlchemy para separar el modelo de persistencia y facilitar una
  futura migración.
- Modelé los ingredientes globalmente y añadí una tabla intermedia para
  conservar cantidad y posición.
- Guardé las cantidades como texto porque TheMealDB devuelve unidades
  heterogéneas difíciles de normalizar sin introducir errores.
- Implementé un `upsert` basado en `external_id` para poder ejecutar el
  importador varias veces sin duplicar recetas.
- No implementé embeddings, PostgreSQL, Docker ni un CRUD completo porque no
  eran necesarios para validar el objetivo principal.

## Ejemplos de ayuda durante debugging

Compartí componentes concretos con la IA para revisarlos. Algunas correcciones
que surgieron de esas revisiones fueron:

- Añadir un `timeout` y `raise_for_status()` al cliente HTTP para distinguir un
  fallo de red de una búsqueda sin resultados.
- Cambiar la búsqueda de ingredientes para utilizar `normalized_name` en lugar
  del nombre original.
- Evitar varios `commit()` durante la creación de una receta y realizar
  `rollback()` si falla su importación.
- Limpiar cadenas vacías y espacios redundantes antes de construir los schemas.
- Detectar que `searchable_text` podía incluir valores como `Category: None`.
- Corregir dependencias y comandos de ejecución que no coincidían con el código
  real.

## Prompts representativos

- "¿Es mejor utilizar Python con SQLite o añadir PostgreSQL y Docker para esta
  prueba?"
- "Revisa este schema Pydantic y compáralo con mis modelos SQLAlchemy."
- "Explícame cómo debe funcionar un repositorio idempotente."
- "Revisa mi cliente de TheMealDB."
- "Revisa mi transformador de recetas."
- "Falta un caso para cuando la búsqueda no devuelve ninguna receta."
- "El README, el programa y el documento sobre IA deben estar alineados con el
  enunciado."

## Qué acepté y qué descarté

No incorporé automáticamente todas las sugerencias. Por ejemplo, descarté
añadir PostgreSQL, Docker, generación de embeddings y un CRUD completo porque
habrían aumentado el alcance sin mejorar la validación de la idea principal.

Sí incorporé propuestas relacionadas con idempotencia, límites de
responsabilidad entre capas, manejo de errores y normalización, después de
revisarlas y probarlas localmente.

## Validación

Comprobé manualmente la ejecución completa contra TheMealDB utilizando una
búsqueda existente y otra inexistente. También repetí la importación sobre la
misma base de datos para verificar que no se duplicaban recetas.

Como siguiente mejora, añadiría pruebas automatizadas para el transformador, el
repositorio idempotente y el comportamiento tolerante a fallos.
