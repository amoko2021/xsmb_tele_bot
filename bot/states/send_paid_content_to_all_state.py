from aiogram.fsm.state import State, StatesGroup

class SendPaidContentToAllState(StatesGroup):
    file_id = State()
    caption = State()
    amount = State()