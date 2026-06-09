import requests


class MealDBClient:
    BASE_URL = "https://www.themealdb.com/api/json/v1/1"

    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.session = requests.Session()

    def search_meals_by_name(self, name: str) -> list[dict]:
        response = self.session.get(
            f"{self.BASE_URL}/search.php",
            params={"s": name},
            timeout=self.timeout,
        )
        response.raise_for_status()

        return response.json().get("meals") or []