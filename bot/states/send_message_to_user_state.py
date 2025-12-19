from aiogram.fsm.state import State, StatesGroup

class SendMessageToUserState(StatesGroup):
    user_id = State()
    message = State()