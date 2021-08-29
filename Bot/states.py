from aiogram.dispatcher.filters.state import StatesGroup, State

class CreateOrderState(StatesGroup):
    Title = State()
    Specialization = State()
    Description = State()
    Files = State()
    Budget = State()

class SearchOrderState(StatesGroup):
    MinBudget = State()
    
class WithdrawState(StatesGroup):
    Requisites = State()
    Sum = State()
    
class AssessmentState(StatesGroup):
    Rating = State()
    Comment = State()
    Criteria = State()
