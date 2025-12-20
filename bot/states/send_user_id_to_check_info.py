from aiogram.fsm.state import State, StatesGroup

class SendIdToCheckInfo(StatesGroup):
    user_id = State()