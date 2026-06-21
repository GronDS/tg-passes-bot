from datetime import datetime

from telegram_bot_calendar import DetailedTelegramCalendar
from telebot.handler_backends import State, StatesGroup

from db import User, Message, Person, TransportDetails, CarryDetails
from markup import user_menu, cancel_menu, pass_add_or_done_menu, \
carry_type_menu
from notifications import notify_pass, notify_transport, notify_carry
from validators import validate_passport, validate_name, validate_date,\
PASSPORT_HINT, NAME_HINT, DATE_HINT

class FormStates(StatesGroup):
    # Пропуск
    pass_full_name = State()
    pass_passport = State()
    pass_valid_from = State()
    # Провоз
    transport_full_name = State()
    transport_passport = State()
    transport_valid_from = State()
    transport_vehicle_model = State()
    transport_vehicle_number = State()
    transport_items = State()
    # Пронос
    carry_full_name = State()
    carry_passport = State()
    carry_valid_from = State()
    carry_type = State()
    carry_items = State()
    carry_removal_date = State()



def register_form_handlers(bot, group_id, threads):
    """Регистрируем все функции, передавая bot, group_id и threads из main.py"""
    def send_calendar(chat_id, text: str):
        calendar, step = DetailedTelegramCalendar(locale='ru').build()
        bot.send_message(chat_id, text, reply_markup=calendar)

    def current_value_hint(data: dict, key: str) -> str:
        """Возвращает подсказку с текущим значением если оно есть"""
        val = data.get(key)
        if val:
            return f"\n\nТекущее значение:\n<code>{val}</code>"
        return ""

    def process_date_input(message, state, date_str):
        """Общая логика обработки выбранной/введённой даты"""
        chat_id = message.chat.id

        with bot.retrieve_data(chat_id) as data:
            data['valid_from'] = date_str

        if state == 'FormStates:pass_valid_from':
            bot.set_state(chat_id, FormStates.pass_full_name)
            with bot.retrieve_data(chat_id) as data:
                if 'persons' not in data:
                    data['persons'] = []
                data['persons'].append({
                    'full_name':  data['full_name'],
                    'passport':   data['passport'],
                    'valid_from': date_str
                })
                count = len(data['persons'])
            bot.send_message(chat_id,
                f"✅ Добавлен человек {count}. Что дальше?",
                reply_markup=pass_add_or_done_menu())

        elif state == 'FormStates:transport_valid_from':
            with bot.retrieve_data(chat_id) as data:
                hint = current_value_hint(data, 'current_vehicle_model')
            bot.set_state(chat_id, FormStates.transport_vehicle_model)
            bot.send_message(chat_id, f'🚛 Введите марку машины:{hint}',
                parse_mode='HTML', reply_markup=cancel_menu())

        elif state == 'FormStates:carry_valid_from':
            bot.set_state(chat_id, FormStates.carry_type)
            bot.send_message(chat_id, 'Что будет проноситься?',
                reply_markup=carry_type_menu())

        elif state == 'FormStates:carry_removal_date':
            with bot.retrieve_data(chat_id) as data:
                data['removal_date'] = date_str
            finish_carry(message)
       
    def handle_form_start(message, form_type: str):
        form_names = {
            'pass':      '🪪 Запрос на пропуск(-а)',
            'transport': '🚛 Провоз материалов',
            'carry':     '👷‍♂️ Пронос материалов'
        }
        if form_type == 'pass':
            bot.set_state(message.chat.id, FormStates.pass_full_name)
            prompt = '👤 Введите ФИО:'
        elif form_type == 'transport':
            bot.set_state(message.chat.id, FormStates.transport_full_name)
            prompt = '👤 Введите ФИО водителя:'
        elif form_type == 'carry':
            bot.set_state(message.chat.id, FormStates.carry_full_name)
            prompt = '👤 Введите ФИО курьера:'

        with bot.retrieve_data(message.chat.id) as data:
            editing_id = data.get('editing_message_id')
            data.clear()
            data['form_type'] = form_type
            if editing_id:
                data['editing_message_id'] = editing_id
                # Загружаем текущие данные заявки
                persons = Person.get_by_message(editing_id)
                if form_type == 'pass' and persons:
                    data['current_valid_from'] = persons[0][2]
                elif form_type == 'transport':
                    person = persons[0] if persons else None
                    details = TransportDetails.get_by_message(editing_id)
                    if person:
                        data['current_full_name'] = person[0]
                        data['current_passport'] = person[1]
                        data['current_valid_from'] = person[2]
                    if details:
                        data['current_vehicle_number'] = details[0]
                        data['current_vehicle_model'] = details[1]
                        data['current_items_list'] = details[2]
                elif form_type == 'carry':
                    person = persons[0] if persons else None
                    details = CarryDetails.get_by_message(editing_id)
                    if person:
                        data['current_full_name'] = person[0]
                        data['current_passport'] = person[1]
                        data['current_valid_from'] = person[2]
                    if details:
                        data['current_carry_type'] = details[0]
                        data['current_items_list'] = details[1]
                        data['current_removal_date'] = details[2]
            if form_type in ('transport', 'carry'):
                prompt += current_value_hint(data, 'current_full_name')

        bot.send_message(message.chat.id,
            f"📋 <b>{form_names[form_type]}</b>\n\n{prompt}",
            parse_mode='HTML', reply_markup=cancel_menu())
        
    def finish_pass(message):
        chat_id = message.chat.id
        try:
            user_info = User(chat_id).check_user_info()
            with bot.retrieve_data(chat_id) as data:
                persons = data.get('persons', [])
                editing_id = data.get('editing_message_id')

            if editing_id:
                # Редактирование — удаляем старых людей, обновляем timestamp
                Person.delete_by_message(editing_id)
                for p in persons:
                    Person(editing_id, p['full_name'],
                        p['passport'], p['valid_from']).save()
                msg_obj = Message('pass', user_info[0])
                msg_obj.message_id = editing_id
                msg_obj.message_number = Message.get_by_id(editing_id)[1]
                msg_obj.update_timestamp()
                notify_pass(bot, group_id, message, msg_obj, 
                            user_info, threads['edited'])
                bot.send_message(chat_id,
                    f"✅ Заявка <b>{msg_obj.message_number}</b> обновлена!",
                    parse_mode='HTML')         
            else:
                # Новая заявка
                msg_obj = Message('pass', user_info[0])
                msg_obj.save()
                for p in persons:
                    Person(msg_obj.message_id, p['full_name'],
                        p['passport'], p['valid_from']).save()
                notify_pass(bot, group_id, message, msg_obj, 
                            user_info, threads['pass'])
                bot.send_message(chat_id,
                    f"✅ Заявка <b>{msg_obj.message_number}</b> отправлена!",
                    parse_mode='HTML')
        except Exception as e:
            print(f"Ошибка finish_pass: {e}")
            bot.send_message(chat_id, '❌ Ошибка при отправке заявки.')
        finally:
            bot.delete_state(chat_id)
            bot.send_message(chat_id, 'Выберите действие:',
                            reply_markup=user_menu())


    def finish_transport(message):
        chat_id = message.chat.id
        try:
            user_info = User(chat_id).check_user_info()

            with bot.retrieve_data(chat_id) as data:
                editing_id = data.get('editing_message_id')
                full_name = data['full_name']
                passport = data['passport']
                valid_from = data['valid_from']
                vehicle_number = data['vehicle_number']
                vehicle_model = data['vehicle_model']
                items_list = data['items_list']

            if editing_id:
                Person.delete_by_message(editing_id)
                TransportDetails.delete_by_message(editing_id)
                Person(editing_id, full_name, passport, valid_from).save()
                TransportDetails(editing_id, vehicle_number,
                                vehicle_model, items_list).save()
                msg_obj = Message('transport', user_info[0])
                msg_obj.message_id = editing_id
                msg_obj.message_number = Message.get_by_id(editing_id)[1]
                msg_obj.update_timestamp()
                notify_transport(bot, group_id, message, msg_obj,
                                user_info, threads['edited'])
                bot.send_message(chat_id,
                    f"✅ Заявка <b>{msg_obj.message_number}</b> обновлена!",
                    parse_mode='HTML')
            else:
                msg_obj = Message('transport', user_info[0])
                msg_obj.save()
                Person(msg_obj.message_id, full_name, passport, valid_from).save()
                TransportDetails(msg_obj.message_id, vehicle_number,
                                vehicle_model, items_list).save()
                notify_transport(bot, group_id, message, msg_obj,
                                 user_info, threads['transport'])
                bot.send_message(chat_id,
                    f"✅ Заявка <b>{msg_obj.message_number}</b> отправлена!",
                    parse_mode='HTML')
        except Exception as e:
            print(f"Ошибка finish_transport: {e}")
            bot.send_message(chat_id, '❌ Ошибка при отправке заявки.')
        finally:
            bot.delete_state(chat_id)
            bot.send_message(chat_id, 'Выберите действие:',
                            reply_markup=user_menu())


    def finish_carry(message):
        chat_id = message.chat.id
        try:
            user_info = User(chat_id).check_user_info()

            with bot.retrieve_data(chat_id) as data:
                editing_id = data.get('editing_message_id')
                full_name = data['full_name']
                passport = data['passport']
                valid_from = data['valid_from']
                carry_type = data['carry_type']
                items_list = data['items_list']
                removal_date = data.get('removal_date')

            if editing_id:
                Person.delete_by_message(editing_id)
                CarryDetails.delete_by_message(editing_id)
                Person(editing_id, full_name, passport, valid_from).save()
                CarryDetails(editing_id, carry_type,
                            items_list, removal_date).save()
                msg_obj = Message('carry', user_info[0])
                msg_obj.message_id = editing_id
                msg_obj.message_number = Message.get_by_id(editing_id)[1]
                msg_obj.update_timestamp()
                notify_carry(bot, group_id, message, msg_obj, 
                             user_info, threads['edited'])
                bot.send_message(chat_id,
                    f"✅ Заявка <b>{msg_obj.message_number}</b> обновлена!",
                    parse_mode='HTML')
            else:
                msg_obj = Message('carry', user_info[0])
                msg_obj.save()
                Person(msg_obj.message_id, full_name, passport, valid_from).save()
                CarryDetails(msg_obj.message_id, carry_type,
                            items_list, removal_date).save()
                notify_carry(bot, group_id, message, msg_obj, 
                             user_info, threads['carry'])
                bot.send_message(chat_id,
                    f"✅ Заявка <b>{msg_obj.message_number}</b> отправлена!",
                    parse_mode='HTML')
        except Exception as e:
            print(f"Ошибка finish_carry: {e}")
            bot.send_message(chat_id, '❌ Ошибка при отправке заявки.')
        finally:
            bot.delete_state(chat_id)
            bot.send_message(chat_id, 'Выберите действие:',
                            reply_markup=user_menu())


    def handle_form_input(message, state):
        chat_id = message.chat.id
        # Отмена в любом шаге
        if message.text == '❌ Отмена':
            bot.delete_state(chat_id)
            bot.send_message(chat_id, 'Заполнение отменено.',
                             reply_markup=user_menu())
            return

        # ── ПРОПУСК ──────────────────────────────────────────
        if state == 'FormStates:pass_full_name':
            # Кнопка "Готово" — завершаем если уже есть хоть один человек
            if message.text == '✅ Готово':
                with bot.retrieve_data(chat_id) as data:
                    persons = data.get('persons', [])
                if persons:
                    finish_pass(message)
                else:
                    bot.send_message(chat_id,
                        '⚠️ Добавьте хотя бы одного человека.')
                return
            # Кнопка "Добавить ещё" или первый ввод — просим ФИО
            if message.text == '➕ Добавить ещё человека':
                bot.send_message(chat_id, '👤 Введите ФИО:')
                return
            if not validate_name(message.text):
                bot.send_message(chat_id, NAME_HINT)
                return
            with bot.retrieve_data(chat_id) as data:
                data['full_name'] = message.text
                hint = current_value_hint(data, 'current_passport')
            bot.set_state(chat_id, FormStates.pass_passport)
            bot.send_message(chat_id,
                f'📄 Введите серию и номер паспорта:{hint}',
                parse_mode='HTML')

        elif state == 'FormStates:pass_passport':
            if not validate_passport(message.text):
                bot.send_message(chat_id, PASSPORT_HINT)
                return
            with bot.retrieve_data(chat_id) as data:
                data['passport'] = message.text
                hint = current_value_hint(data, 'current_valid_from')
            bot.set_state(chat_id, FormStates.pass_valid_from)
            if hint:
                bot.send_message(chat_id, 
                    f'📅 Текущая дата начала действия:{hint}',
                    parse_mode='HTML')
            send_calendar(chat_id, '📅 Выберите дату начала действия пропуска \
                          (или введите текстом):')

        elif state == 'FormStates:pass_valid_from':
            if not validate_date(message.text):
                bot.send_message(chat_id, DATE_HINT)
                return
            process_date_input(message, state, message.text.strip())
        # ── ПРОВОЗ ───────────────────────────────────────────
        elif state == 'FormStates:transport_full_name':
            if not validate_name(message.text):
                bot.send_message(chat_id, NAME_HINT)
                return
            with bot.retrieve_data(chat_id) as data:
                data['full_name'] = message.text
                hint = current_value_hint(data, 'current_passport')
            bot.set_state(chat_id, FormStates.transport_passport)
            bot.send_message(chat_id,
                f'📄 Введите серию и номер паспорта водителя:{hint}',
                parse_mode='HTML')
            
        elif state == 'FormStates:transport_passport':
            if not validate_passport(message.text):
                bot.send_message(chat_id, PASSPORT_HINT)
                return 
            with bot.retrieve_data(chat_id) as data:
                data['passport'] = message.text
                hint = current_value_hint(data, 'current_valid_from')
            bot.set_state(chat_id, FormStates.transport_valid_from)
            if hint:
                bot.send_message(chat_id, f'📅 Текущая дата прихода:{hint}',
            parse_mode='HTML')
            send_calendar(chat_id, '📅 Выберите дату прихода\
                           (или введите текстом):')

        elif state == 'FormStates:transport_valid_from':
            if not validate_date(message.text):
                bot.send_message(chat_id, DATE_HINT)
                return
            process_date_input(message, state, message.text.strip())

        elif state == 'FormStates:transport_vehicle_model':
            with bot.retrieve_data(chat_id) as data:
                data['vehicle_model'] = message.text
                hint = current_value_hint(data, 'current_vehicle_number')
            bot.set_state(chat_id, FormStates.transport_vehicle_number)
            bot.send_message(chat_id, f'🔢 Введите номер машины:{hint}',
                parse_mode='HTML')

        elif state == 'FormStates:transport_vehicle_number':
            with bot.retrieve_data(chat_id) as data:
                data['vehicle_number'] = message.text
                hint = current_value_hint(data, 'current_items_list')
            bot.set_state(chat_id, FormStates.transport_items)
            bot.send_message(chat_id, f'📦 Введите список материалов:{hint}',
        parse_mode='HTML')

        elif state == 'FormStates:transport_items':
            with bot.retrieve_data(chat_id) as data:
                data['items_list'] = message.text
            finish_transport(message)

        # ── ПРОНОС ───────────────────────────────────────────
        elif state == 'FormStates:carry_full_name':
            if not validate_name(message.text):
                bot.send_message(chat_id, NAME_HINT)
                return
            with bot.retrieve_data(chat_id) as data:
                data['full_name'] = message.text
                hint = current_value_hint(data, 'current_passport')
            bot.set_state(chat_id, FormStates.carry_passport)
            bot.send_message(chat_id,
                f'📄 Введите серию и номер паспорта курьера:{hint}',
                parse_mode='HTML')

        elif state == 'FormStates:carry_passport':
            if not validate_passport(message.text):
                bot.send_message(chat_id, PASSPORT_HINT)
                return
            with bot.retrieve_data(chat_id) as data:
                data['passport'] = message.text
                hint = current_value_hint(data, 'current_valid_from')
            bot.set_state(chat_id, FormStates.carry_valid_from)
            if hint:
                bot.send_message(chat_id, f'📅 Текущая дата прихода:{hint}',
                    parse_mode='HTML')
            send_calendar(chat_id, 
                          '📅 Выберите дату прихода (или введите текстом):')

        elif state == 'FormStates:carry_valid_from':
            if not validate_date(message.text):
                bot.send_message(chat_id, DATE_HINT)
                return
            process_date_input(message, state, message.text.strip())

        elif state == 'FormStates:carry_type':
            if message.text not in ('📦 Материалы', '🔧 Оборудование'):
                bot.send_message(chat_id, '⚠️ Выберите один из вариантов.')
                return
            with bot.retrieve_data(chat_id) as data:
                data['carry_type'] = 'materials' if \
                message.text == '📦 Материалы' else 'equipment'
            bot.set_state(chat_id, FormStates.carry_items)
            bot.send_message(chat_id, '📦 Введите список:')

        elif state == 'FormStates:carry_items':
            with bot.retrieve_data(chat_id) as data:
                data['items_list'] = message.text
                carry_type = data.get('carry_type')
            if carry_type == 'equipment':
                bot.set_state(chat_id, FormStates.carry_removal_date)
                send_calendar(chat_id, '📅 Введите дату выноса:')
            else:
                finish_carry(message)

        elif state == 'FormStates:carry_removal_date':
            if not validate_date(message.text):
                bot.send_message(chat_id, DATE_HINT)
                return
            process_date_input(message, state, message.text.strip())

    # Возвращаем функции которые нужны в main.py
    return handle_form_start, handle_form_input, finish_carry,\
          process_date_input