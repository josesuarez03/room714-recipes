import argparse
import logging
from pathlib import Path

from config import configure_logging
from database.session import SessionLocal, create_database
from repositories import RecipeRepository
from services.mealdb_client import MealDBClient
from services.orquestador import ImportStats, Orquestador
from services.recipe_transformer import RecipeTransformer


logger = logging.getLogger(__name__)


def read_recipe_names(file_path: Path) -> list[str]:
    with file_path.open(encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Import recipes from TheMealDB into SQLite."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("recipes.txt"),
        help="Text file containing one recipe name per line.",
    )
    return parser.parse_args()


def main() -> None:
    configure_logging()
    args = parse_arguments()
    create_database()

    try:
        recipe_names = read_recipe_names(args.input)
    except OSError:
        logger.exception("No se pudo leer el fichero '%s'", args.input)
        return

    total_stats = ImportStats()

    with SessionLocal() as session:
        orquestador = Orquestador(
            mealdb_client=MealDBClient(),
            recipe_transformer=RecipeTransformer(),
            recipe_repository=RecipeRepository(session),
        )

        for name in recipe_names:
            stats = orquestador.importar_recetas_por_nombre(name)

            total_stats.recipes_encontradas += stats.recipes_encontradas
            total_stats.recipes_importadas += stats.recipes_importadas
            total_stats.sin_resultados += stats.sin_resultados
            total_stats.errores += stats.errores

    logger.info(
        "Resumen: encontradas=%s, importadas=%s, sin_resultados=%s, errores=%s",
        total_stats.recipes_encontradas,
        total_stats.recipes_importadas,
        total_stats.sin_resultados,
        total_stats.errores,
    )


if __name__ == "__main__":
    main()
