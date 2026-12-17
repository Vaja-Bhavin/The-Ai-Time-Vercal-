import json
from pathlib import Path


_DATA_FILE = Path(__file__).resolve().parent / "interests.json"


def get_interests():
    with _DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)["interests"]
