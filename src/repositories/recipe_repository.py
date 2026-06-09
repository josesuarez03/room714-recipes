from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Recipe, Ingredient, RecipeIngredient
from schemas import RecipeData, RecipeIngredientData


class RecipeRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_external_id(self, external_id: str) -> Recipe | None:
        statement = select(Recipe).where(Recipe.external_id == external_id)
        return self.db.scalar(statement)

    def upsert(self, recipe_data: RecipeData) -> Recipe:
        recipe = self.get_by_external_id(recipe_data.external_id)

        if recipe is None:
            recipe = Recipe(external_id=recipe_data.external_id)
            self.db.add(recipe)

        recipe.name = recipe_data.name
        recipe.category = recipe_data.category
        recipe.area = recipe_data.area
        recipe.instructions = recipe_data.instructions
        recipe.image_url = self._url_to_string(recipe_data.image_url)
        recipe.source_url = self._url_to_string(recipe_data.source_url)
        recipe.youtube_url = self._url_to_string(recipe_data.youtube_url)
        recipe.searchable_text = recipe_data.searchable_text

        recipe.ingredients.clear()
        self.db.flush()

        seen_ingredient_ids: set[int] = set()
        for ingredient_data in recipe_data.ingredients:
            ingredient = self._get_or_create_ingredient(ingredient_data)
            if ingredient.id in seen_ingredient_ids:
                continue
            seen_ingredient_ids.add(ingredient.id)
            recipe.ingredients.append(
                RecipeIngredient(
                    ingredient=ingredient,
                    measure_raw=ingredient_data.measure_raw,
                    position=ingredient_data.position,
                )
            )

        self.db.flush()
        return recipe

    def _get_or_create_ingredient(
        self,
        ingredient_data: RecipeIngredientData,
    ) -> Ingredient:
        statement = select(Ingredient).where(
            Ingredient.normalized_name == ingredient_data.normalized_name
        )
        ingredient = self.db.scalar(statement)

        if ingredient is None:
            ingredient = Ingredient(
                name=ingredient_data.name,
                normalized_name=ingredient_data.normalized_name,
            )
            self.db.add(ingredient)
            self.db.flush()

        return ingredient

    @staticmethod
    def _url_to_string(url: object | None) -> str | None:
        return str(url) if url is not None else None
