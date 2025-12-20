from aiogram.fsm.state import State, StatesGroup

class SendAmountToAdd(StatesGroup):
    user_id = State()
    amount = State()