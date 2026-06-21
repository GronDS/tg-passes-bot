from db import cursor, Person, TransportDetails, CarryDetails

def get_org_name(user_info) -> str:
    org = cursor.execute(
        "SELECT organisation_name FROM organisation WHERE organisation_id = ?",
        (user_info[4],)).fetchone()
    return org[0] if org else "Не указана"

def get_user_header(message, msg, user_info) -> str:
    org_name = get_org_name(user_info)
    return (f"📋 <b>Заявка: {msg.message_number}</b>\n\n"
            f"👤 {message.from_user.first_name}\n"
            f"🔗 @{message.from_user.username}\n"
            f"🏢 {org_name}\n\n")

def notify_pass(bot, group_id, message, msg, user_info, thread_id=None):
    header = get_user_header(message, msg, user_info)
    header += "🪪 <b>Запрос пропусков</b>\n\n<b>Сотрудники:</b>"
    bot.send_message(group_id, header, parse_mode='HTML',
        message_thread_id=thread_id)

    persons = Person.get_by_message(msg.message_id)
    for i, p in enumerate(persons, 1):
        bot.send_message(group_id,
            f"{i}. {p[0]}\n"
            f"   📄 {p[1]}\n"
            f"   📅 с {p[2]}",
            message_thread_id=thread_id)

def notify_transport(bot, group_id, message, msg, user_info, thread_id=None):
    header = get_user_header(message, msg, user_info)
    header += "🚛 <b>Провоз материалов</b>"
    
    person = Person.get_by_message(msg.message_id)[0]
    details = TransportDetails.get_by_message(msg.message_id)
    
    text = (f"{header}\n\n"
            f"<b>Водитель:</b> {person[0]}\n"
            f"📄 {person[1]}\n"
            f"📅 Дата прихода: {person[2]}\n\n"
            f"🚛 {details[1]} — {details[0]}\n"
            f"📦 Материалы: {details[2]}")
    bot.send_message(group_id, text, parse_mode='HTML',
        message_thread_id=thread_id)

def notify_carry(bot, group_id, message, msg, user_info, thread_id=None):
    header = get_user_header(message, msg, user_info)
    header += "👷‍♂️ <b>Пронос материалов</b>"

    person = Person.get_by_message(msg.message_id)[0]
    details = CarryDetails.get_by_message(msg.message_id)

    carry_label = '📦 Материалы' if details[0] == 'materials' else \
        '🔧 Оборудование'

    text = (f"{header}\n\n"
            f"<b>Курьер:</b> {person[0]}\n"
            f"📄 {person[1]}\n"
            f"📅 Дата прихода: {person[2]}\n\n"
            f"{carry_label}: {details[1]}\n"
            )
    if details[2]:
        text += f"\n📅 Дата выноса: {details[2]}"
    bot.send_message(group_id, text, parse_mode='HTML',
        message_thread_id=thread_id)