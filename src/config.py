import logging
import os


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///recipes.db")


def configure_logging() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
