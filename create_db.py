import sqlite3

connection = sqlite3.connect('tg_bot.db')
print('✔   DATABASE CREATED or EXISTS')

cursor = connection.cursor()
print('✔   CONNECTED')

#Категория (пользователя)
cursor.execute(
    """CREATE TABLE IF NOT EXISTS  category(
	category_id INTEGER PRIMARY KEY AUTOINCREMENT,
	category_name TEXT UNIQUE NOT NULL
	);"""
    )
print('✔   TABLE category CREATED or EXISTS')

#Организация
cursor.execute(
    """CREATE TABLE IF NOT EXISTS organisation(
	organisation_id INTEGER PRIMARY KEY AUTOINCREMENT,
	organisation_name TEXT
    );"""
    )
print('✔   TABLE organisation CREATED or EXISTS')

#Пользователь
cursor.execute(
    """CREATE TABLE IF NOT EXISTS user (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_tg_id TEXT NOT NULL,
    user_tg_name TEXT,
    user_first_name TEXT,
    category_id INTEGER,
    organisation_id INTEGER,
	FOREIGN KEY (category_id)  REFERENCES category(category_id),
    FOREIGN KEY (organisation_id)  REFERENCES organisation(organisation_id)
    );"""
    )
print('✔   TABLE user CREATED or EXISTS')

# Заявка
cursor.execute("""CREATE TABLE IF NOT EXISTS message(
    message_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    message_number   TEXT UNIQUE,
    message_category TEXT NOT NULL,
    user_id          INTEGER,
    created_at       TEXT,
    updated_at       TEXT,
    FOREIGN KEY (user_id) REFERENCES user(user_id)
);""")
print('✔   TABLE message CREATED or EXISTS')

# Посетитель
cursor.execute("""CREATE TABLE IF NOT EXISTS person(
    person_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id INTEGER NOT NULL,
    full_name  TEXT,
    passport   TEXT,
    valid_from TEXT,
    FOREIGN KEY (message_id) REFERENCES message(message_id)
);""")
print('✔   TABLE person CREATED or EXISTS')

# Детали провоза
cursor.execute("""CREATE TABLE IF NOT EXISTS transport_details(
    transport_details_id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id           INTEGER NOT NULL UNIQUE,
    vehicle_number       TEXT,
    vehicle_model        TEXT,
    items_list           TEXT,
    FOREIGN KEY (message_id) REFERENCES message(message_id)
);""")
print('✔   TABLE transport_details CREATED or EXISTS')

# Детали проноса
cursor.execute("""CREATE TABLE IF NOT EXISTS carry_details(
    carry_details_id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id       INTEGER NOT NULL UNIQUE,
    carry_type       TEXT,
    items_list       TEXT,
    removal_date     TEXT,
    FOREIGN KEY (message_id) REFERENCES message(message_id)
);""")
print('✔   TABLE carry_details CREATED or EXISTS')

cursor.execute(
    """INSERT OR IGNORE INTO category(category_name) \
        VALUES ('user'),('admin'),('owner');""")
print('✔   The categories are set: «user», «administrator», «owner»')

connection.commit()
connection.close()
print('✔   DONE!')
