from aiogram.fsm.state import State, StatesGroup

class SendPaidContentToUserState(StatesGroup):
    user_id = State()
    file_id = State()
    caption = State()
    amount = State()