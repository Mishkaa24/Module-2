import json
import sys
from pathlib import Path

import database as db

sys.stdout.reconfigure(encoding="utf-8")


def get_source_path():
    local_path = Path("users_data.json")
    if local_path.exists():
        return local_path

    legacy_path = Path(__file__).resolve().parent.parent / "users_data.json"
    if legacy_path.exists():
        return legacy_path

    return None


def migrate():
    source_path = get_source_path()
    if source_path is None:
        print("Файл users_data.json не знайдено.")
        return

    with source_path.open("r", encoding="utf-8") as file:
        users_data = json.load(file)

    db.init_db()
    for user_id, data in users_data.items():
        riddle = data.get("current_riddle") or {}
        db.get_or_create_user(user_id, data.get("first_name", "Мандрівник"))
        db.update_user(
            user_id,
            state=data.get("state", "idle"),
            current_quest=data.get("current_quest"),
            current_riddle_question=riddle.get("question"),
            current_riddle_answer=riddle.get("answer"),
            completed_quests=data.get("completed_quests", 0),
            solved_riddles=data.get("solved_riddles", 0),
        )
        for item in data.get("inventory", []):
            db.add_inventory_item(user_id, item)

    print(f"Успішно перенесено профілів у SQLite: {len(users_data)}")


if __name__ == "__main__":
    migrate()
