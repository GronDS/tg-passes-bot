#!/bin/bash

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo "=================================="
echo "   Обновление бота"
echo "=================================="
echo ""

# Проверка что это git репозиторий
if [ ! -d ".git" ]; then
    echo -e "${RED}Ошибка: эта папка не является git-репозиторием.${NC}"
    echo "Обновление доступно только для версий, установленных через git clone."
    exit 1
fi

# Запоминаем requirements.txt до обновления чтобы сравнить после
OLD_REQUIREMENTS=$(cat requirements.txt 2>/dev/null || echo "")

# Проверка на локальные изменения отслеживаемых файлов
if [ -n "$(git status --porcelain)" ]; then
    echo -e "${YELLOW}⚠ Обнаружены изменённые файлы кода.${NC}"
    echo "Это может произойти если вы редактировали файлы вручную."
    echo ""
    read -p "Сохранить изменения и продолжить обновление? (y/n): " choice
    if [ "$choice" = "y" ]; then
        git stash
        echo -e "${GREEN}✔ Изменения сохранены (можно вернуть командой: git stash pop)${NC}"
    else
        echo "Обновление отменено."
        exit 1
    fi
fi

# Получение последней версии
echo -e "${YELLOW}Загрузка последней версии...${NC}"
git pull
echo -e "${GREEN}✔ Код обновлён${NC}"

# Проверка изменились ли зависимости
NEW_REQUIREMENTS=$(cat requirements.txt 2>/dev/null || echo "")
if [ "$OLD_REQUIREMENTS" != "$NEW_REQUIREMENTS" ]; then
    echo ""
    echo -e "${YELLOW}Обновление зависимостей...${NC}"
    source tg-bot-env/bin/activate
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
    echo -e "${GREEN}✔ Зависимости обновлены${NC}"
fi

echo ""
echo -e "${GREEN}=================================="
echo "   Обновление завершено!"
echo "=================================="
echo ""
echo "Для запуска бота используйте:"
echo "bash  ./start.sh"
echo -e "${NC}"
