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
    #TODO: переделать в цикл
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

def get_dialog_profile_panel():
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []

    buttons.append(InlineKeyboardButton('Вывести деньги', callback_data=f'openWithdrawOfMoney'))

    markup.add(*buttons)

    return markup

def get_dialog_admin_withdraw_panel(withdrawId):
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []

    buttons.append(InlineKeyboardButton('Отменить', callback_data=f'cancelWithdraw {withdrawId}'))
    buttons.append(InlineKeyboardButton('Подтвердить вывод', callback_data=f'applyWithdraw {withdrawId}'))

    markup.add(*buttons)

    return markup