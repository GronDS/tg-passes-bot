#!/bin/bash

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

# Проверка что .env существует
if [ ! -f ".env" ]; then
    echo -e "${RED}Ошибка: файл .env не найден.${NC}"
    echo "Выполните сначала: bash ./install.sh"
    exit 1
fi

# Проверка что БД существует
if [ ! -f "tg_bot.db" ]; then
    echo -e "${RED}Ошибка: база данных не найдена.${NC}"
    echo "Выполните сначала: bash ./install.sh"
    exit 1
fi

# Активация окружения и запуск
source tg-bot-env/bin/activate
echo -e "${GREEN}Запуск бота...${NC}"
echo "Для остановки нажмите Ctrl+C дважды"
echo ""
python3 main.py
