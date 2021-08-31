from Bot import engine, Base, session, dbContext, User, start_bot, registerUser
from Bot.Entities import *
import Bot
from sqlalchemy_utils import database_exists, create_database
from sqlalchemy import func, text, and_

try:
    if not database_exists(engine.url): 
        create_database(engine.url)       
        print("New Database Created") 
    else:
        print("Database Already Exists")
except:
    print("Waiting DB...")
    exit()

Base.metadata.create_all(engine)

if dbContext.query(User).count() == 0:
    user = registerUser(736920899) # Я
    role = Role(user)
    role.init_main_admin()
    user.role = role
    dbContext.add(role)

    user = registerUser(651741256) # Дима
    role = Role(user)
    role.init_main_admin()
    user.role = role
    dbContext.add(role)

    user = registerUser(492075107) # Егор
    role = Role(user)
    role.init_main_admin()
    user.role = role
    dbContext.add(role)

    dbContext.commit()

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