import os

SUPPORT_URL = "https://t.me/i_Tele_2"
STATES = {
    "SEARCH_EXECUTOR": "Поиск исполнителя",
    "FOUND": "Исполнитель найден",
    "WORKED": "Проект в работе",
    "COMPLETED": "Проект выполнен",
    "CANCELED": "Проек отменён",
    "BLOCKED": "Проект заблокирован",
    "WAIT": "Ожидает подтверждения"
}
ROLES = [
    "Гумманитарий",
    "Программист",
    "Юрист",
    "Технарь",
    "Естественник",
    "Экономист",
]
ADMIN_ROLES = {
    "Главный администратор": 10,
    "Администратор": 9,
    "Модератор": 8
}
CRITERIA = [
    "Качество",
    "Профессионализм",
    "Стоимость",
    "Контактность",
    "Сроки", 
    "🐱Котик🐱"
]

if not os.path.exists('./logs'):
    os.mkdir("./logs")
if not os.path.exists('./logs/standart'):
    os.mkdir('./logs/standart')
if not os.path.exists('./logs/chat'):
    os.mkdir('./logs/chat')
if not os.path.exists('./logs/json'):
    os.mkdir('./logs/json')

LOGGING_CONFIG = { 
    'version': 1,
    'disable_existing_loggers': True,
    'formatters': { 
        'standard': { 
            'format': '[%(asctime)s]:[%(levelname)s] %(name)s: %(message)s',
            'datefmt' : '%d.%m.%Y %H:%M:%S'
        },
        'chat': { 
            'format': '[%(asctime)s]: %(message)s',
            'datefmt' : '%d.%m.%Y %H:%M:%S'
        },
        'json': {
            "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
            'format': '[%(asctime)s]:[%(levelname)s] %(name)s: %(message)s',
            'datefmt' : '%d.%m.%Y %H:%M:%S'
        }
    },
    'handlers': { 
        'console': { 
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.StreamHandler',
            'stream': 'ext://sys.stdout',  # Default is stderr
        },
        'file': { 
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join('logs/standart/', 'app.log'),
            'maxBytes': 100000,
            'backupCount': 7,
        },
        'chatFile': { 
            'level': 'INFO',
            'formatter': 'chat',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join('logs/chat/', 'app.chat.log'),
            'maxBytes': 100000,
            'backupCount': 15,
            'encoding': 'utf-8'
        },
        "json": {
            'level': 'INFO',
            'formatter': 'json',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join('logs/json/', 'app.json.log'),
            'maxBytes': 200000,
            'backupCount': 7,
        }
    },
    'loggers': { 
        '': {  # root logger
            'handlers': ['console', 'file', 'json'],
            'level': 'INFO',
            'propagate': False
        },
        'Bot.Handlers.dialog': {
            'handlers': ['chatFile'],
            'level': 'INFO',
            'propagate': False
        },
    } 
}