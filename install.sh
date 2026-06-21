#!/bin/bash

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo "=================================="
echo "   Установка Telegram бота"
echo "=================================="
echo ""

# Проверка и установка Python
echo -e "${YELLOW}Проверка Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo "Python не найден. Устанавливаю..."
    sudo apt-get update -q
    sudo apt-get install -y python3 python3-pip python3-venv
    echo -e "${GREEN}✔ Python установлен${NC}"
else
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo -e "${GREEN}✔ Python $PYTHON_VERSION уже установлен${NC}"
fi

# Проверка pip
if ! command -v pip3 &> /dev/null; then
    echo "Устанавливаю pip..."
    sudo apt-get install -y python3-pip
fi

# Создание виртуального окружения
echo ""
echo -e "${YELLOW}Создание виртуального окружения...${NC}"
if [ ! -d "tg-bot-env" ]; then
    python3 -m venv tg-bot-env
    echo -e "${GREEN}✔ Виртуальное окружение создано${NC}"
else
    echo -e "${GREEN}✔ Виртуальное окружение уже существует${NC}"
fi

# Активация и установка зависимостей
echo ""
echo -e "${YELLOW}Установка зависимостей...${NC}"
source tg-bot-env/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo -e "${GREEN}✔ Зависимости установлены${NC}"

# Создание БД
echo ""
echo -e "${YELLOW}Создание базы данных...${NC}"
python3 create_db.py
echo -e "${GREEN}✔ База данных создана${NC}"

# Запуск мастера настройки
echo ""
echo -e "${YELLOW}Запуск мастера настройки...${NC}"
echo ""
python3 setup.py

echo ""
echo -e "${GREEN}=================================="
echo "   Установка завершена!"
echo "=================================="
echo ""
echo "Для запуска бота используйте:"
echo "bash ./start.sh"
echo -e "${NC}"
