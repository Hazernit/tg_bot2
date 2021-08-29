from constants import CRITERIA
from aiogram.types import ReplyKeyboardRemove, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_executor_panel():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    search_button = KeyboardButton("Поиск заказов")
    profile_button = KeyboardButton("Мой профиль")
    change_type_button = KeyboardButton("Сменить профиль")

    markup.row(search_button, profile_button, change_type_button)

    projects_button = KeyboardButton("Проекты")
    markup.row(projects_button)

    return markup
    
def get_customer_panel():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    create_project_button = KeyboardButton("Создать проект")
    profile_button = KeyboardButton("Мой профиль")
    change_type_button = KeyboardButton("Сменить профиль")

    markup.row(create_project_button, profile_button, change_type_button)

    projects_button = KeyboardButton("Проекты")
    markup.row(projects_button)

    return markup

def get_dialog_customer_panel(show_take = True):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    buttons = []

    if show_take:
        buttons.append(KeyboardButton("Взять исполнителя"))

    buttons.append(KeyboardButton("Выйти"))

    markup.row(*buttons)

    return markup

def get_dialog_executor_panel():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    exit_dialog_button = KeyboardButton("Выйти")

    markup.row(exit_dialog_button)

    return markup

def get_start_panel():
    markup = InlineKeyboardMarkup()

    executor_button = InlineKeyboardButton("Исполнитель", callback_data="executor")
    customer_button = InlineKeyboardButton("Заказчик", callback_data="customer")

    markup.row(executor_button, customer_button)

    return markup

def get_specialty_panel():
    markup = InlineKeyboardMarkup(resize_keyboard = True, selective = True)

    button_3 = InlineKeyboardButton('Гуманитарий', callback_data='selectSpecialty 0')
    button_4 = InlineKeyboardButton('Программист', callback_data='selectSpecialty 1')
    button_5 = InlineKeyboardButton('Юрист', callback_data='selectSpecialty 2')
    button_6 = InlineKeyboardButton('Технарь', callback_data='selectSpecialty 3')
    button_7 = InlineKeyboardButton('Естественник', callback_data='selectSpecialty 4')
    button_8 = InlineKeyboardButton('Экономист', callback_data='selectSpecialty 5')
    button_apply = InlineKeyboardButton('Применить', callback_data='applySpecialty')

    markup.add(button_3, button_4, button_5, button_6, button_7, button_8)
    markup.row(button_apply)

    return markup

def get_specialty_panel_for_create_project():
    markup = InlineKeyboardMarkup(resize_keyboard = True, selective = True)

    button_3 = InlineKeyboardButton('Гуманитарий', callback_data='selectCreateSpecialty 0')
    button_4 = InlineKeyboardButton('Программист', callback_data='selectCreateSpecialty 1')
    button_5 = InlineKeyboardButton('Юрист', callback_data='selectCreateSpecialty 2')
    button_6 = InlineKeyboardButton('Технарь', callback_data='selectCreateSpecialty 3')
    button_7 = InlineKeyboardButton('Естественник', callback_data='selectCreateSpecialty 4')
    button_8 = InlineKeyboardButton('Экономист', callback_data='selectCreateSpecialty 5')

    markup.add(button_3, button_4, button_5, button_6, button_7, button_8)

    return markup


def get_dialog_panel(projectId, tgid, confirmationPay = False, closeProject = False, cancelProject = False):
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []
    if tgid != None:
        buttons.append(InlineKeyboardButton('Начать диалог', callback_data=f'startDialog {projectId} {tgid}'))

    if confirmationPay:
        buttons.append(InlineKeyboardButton('✅Подтвердить оплату', callback_data=f'confirmationPay {projectId}'))

    if closeProject:
        buttons.append(InlineKeyboardButton('Завершить проект', callback_data=f'closeProject {projectId}'))

    if cancelProject:
        buttons.append(InlineKeyboardButton('Отменить проект', callback_data=f'cancelProject {projectId}'))

    markup.add(*buttons)

    return markup

def get_dialog_profile_panel(isExecutor, registerExecutor = False, registerCustomer = False):
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []

    buttons.append(InlineKeyboardButton('Вывести деньги', callback_data=f'openWithdrawOfMoney'))

    if isExecutor:
        buttons.append(InlineKeyboardButton('Изменить теги', callback_data=f'executor'))

    if registerExecutor:
        buttons.append(InlineKeyboardButton('Зарегестрироваться как Исполнитель', callback_data=f'executor'))

    if registerCustomer:
        buttons.append(InlineKeyboardButton('Зарегестрироваться как Заказчик', callback_data=f'customer'))

    markup.add(*buttons)

    return markup

def get_dialog_admin_withdraw_panel(withdrawId):
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []

    buttons.append(InlineKeyboardButton('Отменить', callback_data=f'cancelWithdraw {withdrawId}'))
    buttons.append(InlineKeyboardButton('Подтвердить вывод', callback_data=f'applyWithdraw {withdrawId}'))

    markup.add(*buttons)

    return markup

def get_dialog_rating(type, idOrder):
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []

    for i in range(1, 6):
        buttons.append(InlineKeyboardButton(str(i), callback_data=f'applyRating {type} {idOrder} {i}'))

    markup.add(*buttons)

    return markup

def get_criteria_markup():
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []

    for index, item in enumerate(CRITERIA):
        buttons.append(InlineKeyboardButton(str(item), callback_data=f'selectCriteria {index}'))

    markup.add(*buttons)
    markup.row(InlineKeyboardButton('Применить', callback_data='applyCriteria'))

    return markup

def get_cancel_create_project():
    markup = InlineKeyboardMarkup(row_width=1)

    markup.row(InlineKeyboardButton('Отмена', callback_data='cancelCreateProject'))

    return markup

def get_admin_cancel_project(idOrder):
    markup = InlineKeyboardMarkup(row_width=1)

    markup.row(InlineKeyboardButton('Отмена', callback_data=f'аdminСancelProject {idOrder}'))

    return markup

def get_admin_access_project(idOrder):
    markup = InlineKeyboardMarkup(row_width=1)

    markup.row(InlineKeyboardButton('Принять', callback_data=f'аdminAccessProject {idOrder}'))
    markup.row(InlineKeyboardButton('Отмена', callback_data=f'аdminСancelProject {idOrder}'))

    return markup


def get_admin_access_executor(idExecutor):
    markup = InlineKeyboardMarkup(row_width=1)

    markup.row(InlineKeyboardButton('Принять', callback_data=f'аdminAccessExecutor {idExecutor}'))
    markup.row(InlineKeyboardButton('Отмена', callback_data=f'аdminСancelExecutor {idExecutor}'))

    return markup