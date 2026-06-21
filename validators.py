import re
from datetime import datetime


def validate_passport(text: str) -> bool:
    """Только цифры и пробелы"""
    return bool(re.fullmatch(r'[\d ]+', text.strip()))


def validate_name(text: str) -> bool:
    """Только буквы, пробелы и дефисы"""
    return bool(re.fullmatch(r'[а-яёА-ЯЁa-zA-Z\s\-]+', text.strip()))

def validate_date(text: str) -> bool:
    """Проверяет формат ДД.ММ.ГГ"""
    try:
        datetime.strptime(text.strip(), '%d.%m.%y')
        return True
    except ValueError:
        return False
    
PASSPORT_HINT = '⚠️ Паспорт должен содержать только цифры и пробелы:'
NAME_HINT = '⚠️ ФИО должно содержать только буквы:'
DATE_HINT = '⚠️ Неверный формат даты. Введите в формате ДД.ММ.ГГ,\
    например 07.06.26:'