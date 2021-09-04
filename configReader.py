import os, json

if os.path.exists("config.json"):
    with open("config.json", "r") as f:
        obj = json.loads(f.read())

        TELEGRAM_API_TOKEN = obj['TELEGRAM_API_TOKEN']
        QIWI_SECRET_KEY = obj['QIWI_SECRET_KEY']

        DATABASE_HOST = obj['DATABASE_HOST'] 
        DATABASE_USER = obj['DATABASE_USER']
        DATABASE_PASSWORD = obj['DATABASE_PASSWORD']
        DATABASE_DB = obj['DATABASE_DB']
else:
    TELEGRAM_API_TOKEN = os.environ['TELEGRAM_API_TOKEN']
    QIWI_SECRET_KEY = os.environ['QIWI_SECRET_KEY']

    DATABASE_HOST = os.environ['DATABASE_HOST'] 
    DATABASE_USER = os.environ['DATABASE_USER']
    DATABASE_PASSWORD = os.environ['DATABASE_PASSWORD'] if 'DATABASE_PASSWORD' in os.environ else ''
    DATABASE_DB = os.environ['DATABASE_DB']