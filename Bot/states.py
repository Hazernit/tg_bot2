from aiogram.dispatcher.filters.state import StatesGroup, State

class CreateOrderState(StatesGroup):
    Title = State()
    Description = State()
    Files = State()
    Budget = State()

class SearchOrderState(StatesGroup):
    MinBudget = State()
    
class WithdrawState(StatesGroup):
    Requisites = State()
    Sum = State()
    
