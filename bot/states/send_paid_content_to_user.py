from aiogram.fsm.state import State, StatesGroup

class SendPaidContentToUserState(StatesGroup):
    user_id = State()
    message = State()