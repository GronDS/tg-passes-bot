import os
import time
import logging

from datetime import datetime
from dotenv import load_dotenv
import requests
import telebot
from telebot import types
from telebot.handler_backends import State, StatesGroup
from telebot.storage import StateMemoryStorage
from telegram_bot_calendar import DetailedTelegramCalendar

from db import User, Organisation, Message, connection, cursor
from markup import user_menu, cancel_menu, pass_add_or_done_menu,\
      carry_type_menu, auth_button, requests_list_markup, request_detail_markup
from forms import FormStates, register_form_handlers
from request_view import format_request_details

load_dotenv()
TOKEN=os.getenv('TELEGRAM_API_TOKEN')
GROUP_ID=os.getenv('TELEGRAM_GROUP_ID')

THREAD_PASS = int(os.getenv('THREAD_PASS'))
THREAD_TRANSPORT = int(os.getenv('THREAD_TRANSPORT'))
THREAD_CARRY = int(os.getenv('THREAD_CARRY'))
THREAD_EDITED = int(os.getenv('THREAD_EDITED'))
THREAD_REGISTRATION = int(os.getenv('THREAD_REGISTRATION'))

THREADS = {
    'pass': THREAD_PASS,
    'transport': THREAD_TRANSPORT,
    'carry': THREAD_CARRY,
    'edited': THREAD_EDITED,
    'registration': THREAD_REGISTRATION,
}
# MENU_PHOTO=os.getenv('MENU_PHOTO')


bot = telebot.TeleBot(TOKEN, state_storage=StateMemoryStorage())
handle_form_start, handle_form_input, finish_carry, process_date_input = \
    register_form_handlers(bot, GROUP_ID, THREADS)

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    current_user = User(message.from_user.id)
    try:
        current_user.user_category = current_user.check_user_info()[3]
        current_user.user_first_name = current_user.check_user_info()[2]
    except:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(auth_button)
        bot.send_message(current_user.telegram_id,
            "Пожалуйста, зарегистрируйтесь", reply_markup=markup)
    else:
        user_group = select_user_group(current_user)
        bot.send_message(current_user.telegram_id,
            f"Здравствуйте, {current_user.user_first_name}",
            reply_markup=user_group)

@bot.message_handler(content_types=['text', 'photo', 'video', 'document',
                                    'audio', 'sticker', 'voice'])
def bot_message(message):
    state = bot.get_state(message.chat.id)
    if state:
        handle_form_input(message, state)
    else:
        try:
            if message.text == '🔐 Регистрация':
                markup = types.ReplyKeyboardRemove()
                bot.send_message(message.from_user.id,
                    'Пожалуйста, введите название вашей организации',
                    reply_markup=markup)
                bot.register_next_step_handler(message, save_user)
            elif message.text == '🪪 Запрос на пропуск(-а)':
                handle_form_start(message, 'pass')
            elif message.text == '🚛 Провоз материалов':
                handle_form_start(message, 'transport')
            elif message.text == '👷‍♂️ Пронос материалов':
                handle_form_start(message, 'carry')
            elif message.text == '🔄 Сменить организацию':
                markup = types.ReplyKeyboardRemove()
                bot.send_message(message.chat.id,
                    'Введите название новой организации:',
                    reply_markup=markup)
                bot.register_next_step_handler(message, reset_organisation)
            elif message.text == '📋 Мои заявки':
                current_user = User(message.chat.id)
                user_info = current_user.check_user_info()
                messages = Message.get_user_messages(user_info[0])
                if not messages:
                    bot.send_message(message.chat.id, 'У вас пока нет заявок.')
                else:
                    bot.send_message(message.chat.id, '📋 Ваши заявки:',
                        reply_markup=requests_list_markup(messages[:10]))
        except Exception as ex:
            print(ex)
            start(message)

@bot.callback_query_handler(func=DetailedTelegramCalendar.func())
def calendar_callback(call):
    result, key, step = DetailedTelegramCalendar(locale='ru').process(call.data)
    chat_id = call.message.chat.id

    if not result and key:
        bot.edit_message_reply_markup(chat_id, call.message.message_id, \
                                      reply_markup=key)
        return

    if result:
        date_str = result.strftime('%d.%m.%y')
        state = bot.get_state(chat_id)
        bot.edit_message_text(f"📅 Выбрано: {date_str}",
            chat_id, call.message.message_id)
        process_date_input(call.message, state, date_str)


@bot.callback_query_handler(func=lambda call: call.data.startswith('req'))
def requests_callback(call):
    bot.answer_callback_query(call.id)
    chat_id = call.message.chat.id
    data = call.data

    if data == 'req_list':
        # Возврат к списку заявок
        current_user = User(chat_id)
        user_info = current_user.check_user_info()
        messages = Message.get_user_messages(user_info[0])
        if not messages:
            bot.edit_message_text('У вас пока нет заявок.',
                chat_id, call.message.message_id)
        else:
            bot.edit_message_text('📋 Ваши заявки:',
                chat_id, call.message.message_id,
                reply_markup=requests_list_markup(messages[:10]))

    elif data.startswith('req:'):
        # Детальный просмотр заявки
        message_id = int(data.split(':')[1])
        msg_row = Message.get_by_id(message_id)
        if not msg_row:
            bot.answer_callback_query(call.id, 'Заявка не найдена.',
                                      show_alert=True)
            return
        text = format_request_details(msg_row)
        bot.edit_message_text(text, chat_id, call.message.message_id,
            parse_mode='HTML',
            reply_markup=request_detail_markup(message_id))

    elif data.startswith('req_edit:'):
        message_id = int(data.split(':')[1])
        msg_row = Message.get_by_id(message_id)
        if not msg_row:
            bot.answer_callback_query(call.id, 'Заявка не найдена.',
                                    show_alert=True)
            return
        category = msg_row[2]
        # Сначала устанавливаем состояние, потом сохраняем данные
        if category == 'pass':
            bot.set_state(chat_id, FormStates.pass_full_name)
        elif category == 'transport':
            bot.set_state(chat_id, FormStates.transport_full_name)
        elif category == 'carry':
            bot.set_state(chat_id, FormStates.carry_full_name)
        with bot.retrieve_data(chat_id) as d:
            d['editing_message_id'] = message_id
        handle_form_start(call.message, category)

def save_user(message):
	try:
		user_name = message.from_user.username
		user_first_name = message.from_user.first_name
		telegram_id = message.from_user.id
		user_organisation = Organisation(organisation_name=message.text)
		user_organisation.check_organisation()
		new_user = User(telegram_id, user_name, user_first_name, 
				  user_organisation.organisation_id)
		new_user.add_new_user_in_db()
		notification_text = (
                  f"""✅ <b>Новый пользователь зарегистрировался!</b>
		👤 Имя: {user_first_name}
		🔗 Username: @{user_name}
		🆔 User ID: <code>{telegram_id}</code>
		🏢 Организация: <i>{user_organisation.organisation_name}</i>"""
							)

		bot.send_message(chat_id=GROUP_ID, text=notification_text,\
                    parse_mode='HTML', message_thread_id=THREAD_REGISTRATION)
		start(message)
	except Exception as ex:
		print(ex)
		bot.send_message(message.chat.id, 'Ошибка ввода')
		start(message)
            
def reset_organisation(message):
    try:
        telegram_id = message.from_user.id
        new_org = Organisation(organisation_name=message.text)
        new_org.check_organisation()
        current_user = User(telegram_id)
        current_user.reset_organisation(new_org.organisation_id)
        bot.send_message(message.chat.id,
            f"✅ Организация обновлена на <i>{new_org.organisation_name}</i>",
            parse_mode='HTML')
        start(message)
    except Exception as e:
        print(f"Ошибка reset_organisation: {e}")
        bot.send_message(message.chat.id, '❌ Ошибка. Попробуйте ещё раз.')
        start(message)
		
def select_user_group(current_user):
	if current_user.user_category == 1:
		return user_menu()
	else:
		print('group_eror')
		pass

print('=====STARTING=====')
if __name__ == '__main__':
	
	# Запуск бота
	while True:
		try:
			bot.infinity_polling(timeout=60, logger_level=0)
		except requests.exceptions.ReadTimeout as e:
			logging.error(f'{time.ctime()} START Read timeout error: {str(e)}')
			time.sleep(60)
		except requests.exceptions.ConnectionError as e:
			logging.error(f'{time.ctime()} Connection error: {str(e)}')
			time.sleep(60)
		except telebot.apihelper.ApiException as e:
			if '502' in str(e):
				logging.error(
					f'{time.ctime()} 502 Bad Gateway error: {str(e)}')
				logging.info(
					f'Ожидание {1800 / 60} минут перед повторной попыткой.')
				time.sleep(1800)
			else:
				pass
				logging.error(
					f'{time.ctime()} START Telegram API error: {str(e)}')
				time.sleep(60)
		except Exception as e:
			logging.error(f'{time.ctime()} START Unexpected error: {str(e)}')
		
			time.sleep(60)