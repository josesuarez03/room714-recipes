from schemas import RecipeIngredientData, RecipeData


class RecipeTransformer:
    def _normalize_ingredient_name(self, name: str) -> str:
        return " ".join(name.lower().split())
    
    def _extract_ingredients(self, meal_data: dict) -> list[RecipeIngredientData]:
        ingredients = []
        for i in range(1, 21):
            ingredient_name = self._optional(meal_data.get(f"strIngredient{i}"))
            measure_raw = self._optional(meal_data.get(f"strMeasure{i}"))
            if ingredient_name is not None:
                ingredients.append(
                    RecipeIngredientData(
                        name=ingredient_name,
                        normalized_name=self._normalize_ingredient_name(ingredient_name),
                        measure_raw=measure_raw,
                        position=i
                    )
                )
        return ingredients
    
    def _build_searchable_text(self, name: str, category: str | None,  area: str | None, instructions: str, ingredients: list[RecipeIngredientData]) -> str:
        parts = [
            f"Recipe: {name}",
            f"Category: {category}" if category else None,
            f"Area: {area}" if area else None,
            f"Instructions: {instructions}",
        ]
        for ingredient in ingredients:
            parts.append(f"Ingredient: {ingredient.name}")
        return " ".join(part for part in parts if part).lower()
    
    def _required(self, value: object, field_name: str) -> str:
        cleaned = self._optional(value)

        if cleaned is None:
            raise ValueError(f"Campo '{field_name}' faltante")

        return cleaned

    def _optional(self, value: object) -> str | None:
        if not isinstance(value, str):
            return None

        cleaned = " ".join(value.split())
        return cleaned or None
    
    def transform_meal_data(self, meal_data: dict) -> RecipeData:
        
        ingredients = self._extract_ingredients(meal_data)

        name = self._required(meal_data.get("strMeal"), "strMeal")
        instructions = self._required(
            meal_data.get("strInstructions"),
            "strInstructions",
        )
    
        return RecipeData(
            external_id=self._required(meal_data.get("idMeal"), "idMeal"),
            name=name,
            category=self._optional(meal_data.get("strCategory")),
            area=self._optional(meal_data.get("strArea")),
            instructions=instructions,
            image_url=self._optional(meal_data.get("strMealThumb")),
            source_url=self._optional(meal_data.get("strSource")),
            youtube_url=self._optional(meal_data.get("strYoutube")),
            ingredients=ingredients,
            searchable_text=self._build_searchable_text(
                name=name,
                category=self._optional(meal_data.get("strCategory")),
                area=self._optional(meal_data.get("strArea")),
                instructions=instructions,
                ingredients=ingredients,
            ),
        )
