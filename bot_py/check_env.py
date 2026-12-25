import os
import sys

from dotenv import load_dotenv

sys.stdout.reconfigure(encoding="utf-8")
load_dotenv()

for key in ["BOT_TOKEN", "TREASURE_CODE"]:
    if os.getenv(key):
        print(f"[OK] {key} присутній")
    else:
        print(f"[FAIL] {key} відсутній у .env")
