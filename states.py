from aiogram.fsm.state import State, StatesGroup

class GiftStates(StatesGroup):
    """Состояния для загрузки подарка"""
    waiting_for_new_file = State()