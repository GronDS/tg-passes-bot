import os
import sys
import subprocess

GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
RED = '\033[0;31m'
BLUE = '\033[0;34m'
NC = '\033[0m'

def print_step(n, text):
    print(f"\n{BLUE}[Шаг {n}]{NC} {text}")
    print("-" * 40)

def print_ok(text):
    print(f"{GREEN}✔ {text}{NC}")

def print_warn(text):
    print(f"{YELLOW}⚠ {text}{NC}")

def ask(prompt):
    while True:
        value = input(f"{prompt}: ").strip()
        if value:
            return value
        print_warn("Это поле обязательно. Попробуйте ещё раз.")

print(f"""
{GREEN}================================
   Мастер настройки Telegram бота
================================{NC}
""")

# ── ШАГ 1: Токен ─────────────────────────────────────────────────
print_step(1, "Токен бота")
print("""
1. Откройте Telegram и найдите @BotFather
2. Отправьте /newbot и следуйте инструкциям
3. Скопируйте токен который пришлёт BotFather
""")

TOKEN = ask("Вставьте токен бота")

# Записываем временный .env только с токеном чтобы get_chat_id.py мог запуститься
with open(".env", "w") as f:
    f.write(f"TELEGRAM_API_TOKEN='{TOKEN}'\n")

# ── ШАГ 2: ID группы и тем ───────────────────────────────────────
print_step(2, "Настройка группы")
print("""
Убедитесь что вы:
1. Создали группу в Telegram
2. Добавили бота и сделали его администратором
3. Включили темы (Управление группой → Темы)
4. Создали 5 тем: Регистрация, Пропуска, Провоз, Пронос, Изменённые заявки

Сейчас запустим вспомогательный скрипт.
Зайдите в КАЖДУЮ из 5 тем и отправьте /get_id
Запишите ID которые покажет бот, затем нажмите Ctrl+C
""")

input(f"{YELLOW}Нажмите Enter чтобы запустить скрипт...{NC}")
print_warn("Запускаю get_chat_id.py... Нажмите Ctrl+C когда получите все ID")
print()

try:
    subprocess.run([sys.executable, "get_chat_id.py"])
except KeyboardInterrupt:
    pass

# ── ШАГ 3: Ввод полученных ID ────────────────────────────────────
print_step(3, "Введите полученные ID")
print()

GROUP_ID           = ask("chat_id группы")
THREAD_REGISTRATION = ask("thread_id темы 'Регистрация'")
THREAD_PASS        = ask("thread_id темы 'Пропуска'")
THREAD_TRANSPORT   = ask("thread_id темы 'Провоз'")
THREAD_CARRY       = ask("thread_id темы 'Пронос'")
THREAD_EDITED      = ask("thread_id темы 'Изменённые заявки'")

# ── ШАГ 4: Запись .env ───────────────────────────────────────────
print_step(4, "Сохранение настроек")

with open(".env.template", "r") as f:
    env_content = f.read()

env_content = env_content.replace("'BOT_TOKEN'", f"'{TOKEN}'")
env_content = env_content.replace("'GROUP_ID'", f"'{GROUP_ID}'")
env_content = env_content.replace("'THREAD_PASS'", f"'{THREAD_PASS}'")
env_content = env_content.replace("'THREAD_TRANSPORT'", f"'{THREAD_TRANSPORT}'")
env_content = env_content.replace("'THREAD_CARRY'", f"'{THREAD_CARRY}'")
env_content = env_content.replace("'THREAD_EDITED'", f"'{THREAD_EDITED}'")
env_content = env_content.replace("'THREAD_REGISTRATION'", f"'{THREAD_REGISTRATION}'")

with open(".env", "w") as f:
    f.write(env_content)

print_ok(".env сохранён")

print(f"""
{GREEN}================================
   Настройка завершена!
================================{NC}

Для запуска бота введите:
   {YELLOW}./start.sh{NC}
""")
