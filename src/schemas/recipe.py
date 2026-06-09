from pydantic import BaseModel, Field, HttpUrl

class RecipeIngredientData(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    normalized_name: str = Field(min_length=1, max_length=255)
    measure_raw: str | None = Field(default=None, max_length=255)
    position: int = Field(ge=1)


class RecipeData(BaseModel):
    external_id: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=255)
    category: str | None = Field(default=None, max_length=100)
    area: str | None = Field(default=None, max_length=100)
    instructions: str = Field(min_length=1)
    searchable_text: str = Field(min_length=1)
    image_url: HttpUrl | None = None
    source_url: HttpUrl | None = None
    youtube_url: HttpUrl | None = None
    ingredients: list[RecipeIngredientData] = Field(min_length=1)