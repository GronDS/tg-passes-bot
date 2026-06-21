# from itertools import batched
from telebot import types

auth_button = types.KeyboardButton('🔐 Регистрация')

def user_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        types.KeyboardButton('🪪 Запрос на пропуск(-а)'),
        types.KeyboardButton('🚛 Провоз материалов'),
        types.KeyboardButton('👷‍♂️ Пронос материалов'),
        types.KeyboardButton('📋 Мои заявки'),
        types.KeyboardButton('🔄 Сменить организацию')
    )
    return markup

def cancel_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton('❌ Отмена'))
    return markup

def pass_add_or_done_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    markup.add(
        types.KeyboardButton('➕ Добавить ещё человека'),
        types.KeyboardButton('✅ Готово'),
        types.KeyboardButton('❌ Отмена')
    )
    return markup

def carry_type_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    markup.add(
        types.KeyboardButton('📦 Материалы'),
        types.KeyboardButton('🔧 Оборудование'),
        types.KeyboardButton('❌ Отмена')
    )
    return markup

def requests_list_markup(messages: list):
    """Список заявок"""
    markup = types.InlineKeyboardMarkup(row_width=1)
    labels = {'pass': '🪪', 'transport': '🚛', 'carry': '👷‍♂️'}
    for msg in messages:
        message_id, number, category, created_at = msg
        emoji = labels.get(category, '📋')
        markup.add(types.InlineKeyboardButton(
            f"{emoji} {number} | {created_at[:10]}",
            callback_data=f"req:{message_id}"
        ))
    return markup

def request_detail_markup(message_id: int):
    """Кнопки под просмотром заявки"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton('✏️ Изменить', 
                                   callback_data=f"req_edit:{message_id}"),
        types.InlineKeyboardButton('🔙 Назад', 
                                   callback_data='req_list')
    )
    return markup

if __name__ == '__main__':
	pass