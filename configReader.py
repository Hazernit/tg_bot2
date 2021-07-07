import json, os

path = "config.json" if os.path.exists("config.json") else "config.local.json"

with open(path, "r") as f:
    obj = json.loads(f.read())

    TELEGRAM_API_TOKEN = obj["TELEGRAM_API_TOKEN"]
    QIWI_SECRET_KEY = obj["QIWI_SECRET_KEY"]

    DATABASE = obj["DATABASE"]