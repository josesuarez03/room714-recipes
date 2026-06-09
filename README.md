# Room714 Recipes

Aplicación de línea de comandos que lee nombres de recetas desde un fichero de
texto, consulta todas las coincidencias en
[TheMealDB](https://www.themealdb.com/api.php), transforma los resultados y los
almacena en una base de datos SQLite.

El proyecto representa la primera fase de un futuro sistema de recomendación:
comparar los ingredientes disponibles en el carrito de un cliente con los
ingredientes necesarios para completar distintas recetas.

## Funcionalidades

- Lee un término de búsqueda por línea desde un fichero de texto.
- Consulta el endpoint gratuito `/api/json/v1/1/search.php?s={nombre}`.
- Valida las recetas transformadas mediante Pydantic.
- Normaliza los nombres de ingredientes para evitar duplicados.
- Almacena recetas, ingredientes y cantidades mediante SQLAlchemy.
- Genera un campo `searchable_text` preparado para futuros procesos de IA.
- Actualiza recetas previamente importadas utilizando su identificador externo.
- Registra errores y continúa procesando el resto de recetas.
- Muestra un resumen final con resultados encontrados, importados y fallidos.

## Stack tecnológico

- Python 3.11+
- Requests para las consultas HTTP.
- Pydantic 2 para validar los datos transformados.
- SQLAlchemy 2 como capa de persistencia.
- SQLite como base de datos.

Se eligió SQLite porque permite entregar una prueba autocontenida, sencilla de
ejecutar y sin infraestructura adicional. El uso de SQLAlchemy facilita una
futura migración a PostgreSQL si el volumen o los requisitos de producción lo
exigieran.

## Estructura

```text
src/
├── main.py                         # CLI, lectura del fichero y resumen
├── config.py                       # Configuración de base de datos y logging
├── database/
│   └── session.py                  # Motor y sesiones SQLAlchemy
├── models/
│   ├── base.py                     # Base declarativa y timestamps
│   ├── ingredient.py               # Modelo Ingredient
│   └── recipe.py                   # Modelos Recipe y RecipeIngredient
├── schemas/
│   └── recipe.py                   # Contratos Pydantic
├── repositories/
│   └── recipe_repository.py        # Persistencia e idempotencia
└── services/
    ├── mealdb_client.py            # Cliente HTTP de TheMealDB
    ├── recipe_transformer.py       # Limpieza y transformación
    └── orquestador.py              # Coordinación, transacciones y errores
```

## Modelo de datos

```mermaid
erDiagram
    RECIPE ||--o{ RECIPE_INGREDIENT : contiene
    INGREDIENT ||--o{ RECIPE_INGREDIENT : participa

    RECIPE {
        integer id PK
        string external_id UK
        string name
        string category
        string area
        text instructions
        text searchable_text
    }

    INGREDIENT {
        integer id PK
        string name
        string normalized_name UK
    }

    RECIPE_INGREDIENT {
        integer recipe_id PK,FK
        integer ingredient_id PK,FK
        string measure_raw
        integer position
    }
```

La tabla intermedia `recipe_ingredients` modela la relación muchos-a-muchos y
conserva la cantidad original y la posición del ingrediente. Las cantidades se
guardan como texto porque TheMealDB devuelve formatos heterogéneos como
`1 cup`, `2 tbsp` o `to taste`.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecución

El fichero de entrada debe contener un término de búsqueda por línea:

```text
Arrabiata
Chicken
Beef Wellington
```

Desde la raíz del proyecto:

```bash
PYTHONPATH=src python -m main --input recipes.txt
```

Si no se indica `--input`, se utiliza `recipes.txt`. La base de datos se crea
automáticamente como `recipes.db`.

La ubicación de la base de datos y el nivel de logging son configurables:

```bash
DATABASE_URL=sqlite:///other-recipes.db LOG_LEVEL=DEBUG \
PYTHONPATH=src python -m main --input recipes.txt
```

## Flujo de procesamiento

1. `main.py` lee y limpia los términos del fichero.
2. `MealDBClient` busca todas las recetas asociadas a cada término.
3. `RecipeTransformer` limpia, normaliza y valida cada respuesta.
4. `RecipeRepository` crea o actualiza la receta y sus ingredientes.
5. `Orquestador` confirma cada receta o revierte sus cambios si falla.
6. El programa continúa con las recetas restantes y muestra un resumen.

## Preparación para IA y recomendación

Los datos se almacenan en dos representaciones complementarias:

- Un modelo relacional normalizado, adecuado para comparar los ingredientes de
  una receta con los productos disponibles en un carrito.
- Un campo `searchable_text` por receta, que agrupa nombre, categoría, región,
  instrucciones e ingredientes en texto limpio.

`searchable_text` puede utilizarse posteriormente para generar embeddings,
realizar búsqueda semántica o alimentar un LLM. Esta prueba no genera
embeddings ni implementa el recomendador final, porque su objetivo es preparar
y persistir los datos necesarios para esas fases.

## Decisiones técnicas

### Importación idempotente

`external_id`, proporcionado por TheMealDB, identifica cada receta de forma
única. Si una receta ya existe, se actualizan sus datos y relaciones en lugar
de crear un duplicado.

### Normalización de ingredientes

Cada ingrediente conserva su nombre original y un `normalized_name` en
minúsculas y sin espacios redundantes. Este último se utiliza para reutilizar
ingredientes entre recetas.

### Tolerancia a fallos

Los errores HTTP, de validación o persistencia se registran mediante logging.
Cada receta se confirma de forma independiente, por lo que un error no detiene
el procesamiento completo.

## Limitaciones y mejoras futuras

- Añadir pruebas unitarias y de integración automatizadas.
- Añadir reintentos HTTP con backoff ante errores temporales.
- Normalizar cantidades y unidades de medida.
- Eliminar ingredientes que queden sin recetas asociadas.
- Migrar a PostgreSQL y utilizar `pgvector` para búsqueda semántica.
- Generar embeddings desde `searchable_text`.
- Implementar la puntuación de recetas según productos del carrito.
- Añadir Docker para una ejecución completamente reproducible.

## Uso de IA

El uso de IA durante el desarrollo, los prompts representativos y el reparto de
decisiones se documentan en [AI_USAGE.md](AI_USAGE.md).
