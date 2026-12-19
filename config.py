
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "matrimonial.db"

TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

SECRET_KEY = os.environ.get(
    "VIVAHA_SECRET_KEY",
    "vivaha-ai-development-key-change-before-deployment"
)

DEBUG = True

PERSONAL_WEIGHT = 40
HOROSCOPE_WEIGHT = 30
AI_WEIGHT = 30

assert PERSONAL_WEIGHT + HOROSCOPE_WEIGHT + AI_WEIGHT == 100

DATA_DIR.mkdir(parents=True, exist_ok=True)
