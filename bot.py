import logging.config
from constants import LOGGING_CONFIG
logging.config.dictConfig(LOGGING_CONFIG)

logger = logging.getLogger(__name__)

logger.info("Initialization of modules...")

from Bot import engine, Base, create_new_session, User, start_bot, registerUser
from Bot.Entities import *
from sqlalchemy_utils import database_exists, create_database
import time


while True: 
    try:
        if not database_exists(engine.url): 
            create_database(engine.url)       
            logger.info("New Database Created") 
        else:
            logger.info("Database already exists")

        break
    except:
        logger.error("Error creating database. Waiting DB...")
        time.sleep(1)

Base.metadata.create_all(engine)

with create_new_session() as session:
    if session.query(User).count() == 0:
        user = registerUser(session, 736920899) # Я
        role = Role(user)
        role.init_main_admin()
        user.role = role
        session.add(role)

        user = registerUser(session, 651741256) # Дима
        role = Role(user)
        role.init_main_admin()
        user.role = role
        session.add(role)

        user = registerUser(session, 492075107) # Егор
        role = Role(user)
        role.init_main_admin()
        user.role = role
        session.add(role)

        session.commit()

        logger.info("Administrator accounts created")

logger.info("Starting bot...")
start_bot()

# TODO
    # 1. Сделать отмену загрузки приложения при создании проекта 
    # 2. Сделать отмену проекта для заказчика
    # 3. Сделать выбор нескольких профессий и их дальнейщее изменение
    # 4. Вывод средств
    # 5. Админка
    # 6. Подтверждение работы исполнителя только от админа
    #TODO 7. Фильтрация проектов в Проекты
    #TODO 8. Выбор направления при создании проекта
    # 9. Логирование 
    # 10. Отмена проекта во время создания
    #TODO 11. Система отзывов и оценок
# 12. Автоматизация вывода средств
# TODO