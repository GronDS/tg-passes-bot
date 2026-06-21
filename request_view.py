from db import Person, TransportDetails, CarryDetails

def format_request_details(msg_row: tuple) -> str:
    """Форматирует детали заявки для отображения пользователю"""
    message_id, number, category, created_at, updated_at = msg_row[0], \
        msg_row[1], msg_row[2], msg_row[4], msg_row[5]

    header = (f"📋 <b>{number}</b>\n"
              f"📅 Создана: {created_at[:10]}\n")
    if updated_at != created_at:
        header += f"✏️ Изменена: {updated_at[:10]}\n"
    header += "\n"

    if category == 'pass':
        persons = Person.get_by_message(message_id)
        body = "🪪 <b>Запрос пропусков</b>\n\n"
        for i, p in enumerate(persons, 1):
            body += (f"{i}. <code>{p[0]}</code>\n"
                     f"   📄 <code>{p[1]}</code>\n"
                     f"   📅 с <code>{p[2]}</code>\n\n")

    elif category == 'transport':
        person = Person.get_by_message(message_id)[0]
        details = TransportDetails.get_by_message(message_id)
        body = (f"🚛 <b>Провоз материалов</b>\n\n"
                f"👤 <code>{person[0]}</code>\n"
                f"📄 <code>{person[1]}</code>\n"
                f"📅 <code>{person[2]}</code>\n\n"
                f"🚛 <code>{details[1]}</code> — <code>{details[0]}</code>\n"
                f"📦 <code>{details[2]}</code>\n")

    elif category == 'carry':
        person = Person.get_by_message(message_id)[0]
        details = CarryDetails.get_by_message(message_id)
        carry_label = '📦 Материалы' if details[0] == 'materials' \
                      else '🔧 Оборудование'
        body = (f"👷‍♂️ <b>Пронос материалов</b>\n\n"
                f"👤 <code>{person[0]}</code>\n"
                f"📄 <code>{person[1]}</code>\n"
                f"📅 <code>{person[2]}</code>\n\n"
                f"{carry_label}:\n<code>{details[1]}</code>\n")
        if details[2]:
            body += f"📅 Дата выноса: <code>{details[2]}</code>\n"

    return header + body

if __name__ == '__main__':
	pass