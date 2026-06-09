import logging
from dataclasses import dataclass

from repositories import RecipeRepository

from .mealdb_client import MealDBClient
from .recipe_transformer import RecipeTransformer


logger = logging.getLogger(__name__)


@dataclass
class ImportStats:
    recipes_encontradas: int = 0
    recipes_importadas: int = 0
    sin_resultados: int = 0
    errores: int = 0


class Orquestador:
    def __init__(
        self,
        mealdb_client: MealDBClient,
        recipe_transformer: RecipeTransformer,
        recipe_repository: RecipeRepository,
    ):
        self.mealdb_client = mealdb_client
        self.recipe_transformer = recipe_transformer
        self.recipe_repository = recipe_repository

    def importar_recetas_por_nombre(self, name: str) -> ImportStats:
        stats = ImportStats()

        try:
            meals_data = self.mealdb_client.search_meals_by_name(name)
        except Exception:
            stats.errores += 1
            logger.exception("Error al buscar recetas para '%s'", name)
            return stats

        if not meals_data:
            stats.sin_resultados += 1
            logger.warning("No se encontraron recetas para '%s'", name)
            return stats

        stats.recipes_encontradas = len(meals_data)

        for meal_data in meals_data:
            try:
                recipe_data = self.recipe_transformer.transform_meal_data(
                    meal_data
                )
                self.recipe_repository.upsert(recipe_data)
                self.recipe_repository.db.commit()
                stats.recipes_importadas += 1

            except Exception:
                self.recipe_repository.db.rollback()
                stats.errores += 1
                logger.exception(
                    "Error al importar receta '%s'",
                    meal_data.get("strMeal", "desconocida"),
                )

        return stats