
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "data", "data.json")


def default_data():
    return {
        "schema_version": 1,
        "tasks": [],
        "mood": None,
        "journal": [],
        "focus": {
            "accumulated_seconds": 0,
            "is_running": False,
            "started_at": None
        }
    }


def load_data():
    if not os.path.exists(FILE_PATH):
        return default_data()

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)

            if not data:
                return default_data()

            return data

    except (json.JSONDecodeError, OSError):
        return default_data()


def save_data(data):
    os.makedirs(os.path.dirname(FILE_PATH), exist_ok=True)

    temp_path = FILE_PATH + ".tmp"

    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    os.replace(temp_path, FILE_PATH)