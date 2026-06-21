# **Подготовка к первому запуску**

Для работы бота необходим Linux или WSL на Windows.
Установка WSL: [инструкция на Habr](https://habr.com/ru/companies/microsoft/articles/571066/)

**Linux(WSL) / macOS:**

- Запустите терминал в папке, где хотите хранить репозиторий проекта и введите команды :

```bash
>.../work
git clone https://github.com/GronDS/tg-passes-bot.git
cd tg-passes-bot
bash ./install.sh
```


# **Регулярный запуск**

- Запустите терминал в папке `tg-passes-bot` и введите команды :

**Linux(WSL) / macOS:**

```bash
>.../tg-passes-bot
bash ./start.sh
```

- Для прерывания работы бота нажмите `Ctrl+C` в терминале (дважды).

# **Обновление**

- Запустите терминал в папке `tg-passes-bot` и введите команду:

**Linux(WSL) / macOS:**

```bash
bash ./update.sh
```
