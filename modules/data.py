import json
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache
def load_roles():
    return json.loads((DATA_DIR / "roles.json").read_text(encoding="utf-8"))


@lru_cache
def load_courses():
    return json.loads((DATA_DIR / "courses.json").read_text(encoding="utf-8"))
