import sqlite3
from datetime import datetime

connection = sqlite3.connect('tg_bot.db', check_same_thread=False)
cursor = connection.cursor()

class Organisation():
    def __init__(self,organisation_id:int|None=None, 
                 organisation_name:str|None=None):
        self.organisation_id = organisation_id
        self.organisation_name = organisation_name

    def check_organisation(self)->int|None:
        while True:
            organisation_info = cursor.execute(
                """SELECT organisation_id FROM organisation
                WHERE organisation_name = ?""",
                (self.organisation_name,)).fetchone()
    
            if organisation_info:
                self.organisation_id = organisation_info[0]
                break
            else:
                cursor.execute(
                """INSERT into "organisation" (organisation_name) values (?)""",
                (self.organisation_name,)
                        )
                continue

class User():
    def __init__(self,telegram_id:int, user_name:str|None=None, 
                 user_first_name:str|None=None, 
                 user_organisation_id:str|None=None, user_category:str='user'):
        self.telegram_id = telegram_id
        self.user_name = user_name
        self.user_first_name = user_first_name
        self.user_category = user_category
        self.user_organisation_id = user_organisation_id

    #getting user_category from table user in tg_bot.db
    def check_user_info(self)->tuple|None:
        user_info = cursor.execute(
            """SELECT user_id, user_tg_name, user_first_name, category_id,
            organisation_id FROM user WHERE user_tg_id = ?""",
            (self.telegram_id,)).fetchall()
        if user_info:
            return user_info[0]
        else:
            return None
        
    def add_new_user_in_db(self):
        cursor.execute(
            """INSERT into "user" (user_tg_id, user_tg_name, user_first_name,\
                category_id, organisation_id) values (?, ?, ?, ?, ?)""", 
                (self.telegram_id, self.user_name, self.user_first_name, 1, 
                 self.user_organisation_id)
                       )
        connection.commit()
        print('NEW USER ADDED')

    def delete_user(self):
        cursor.execute(
            "DELETE FROM user WHERE user_tg_id = ?", (self.telegram_id,))
        connection.commit()

    def reset_organisation(self, new_organisation_id: int):
        cursor.execute(
            "UPDATE user SET organisation_id = ? WHERE user_tg_id = ?",
            (new_organisation_id, self.telegram_id))
        connection.commit()
        
# ####################################
class Message():
    def __init__(self, message_category: str, user_id: int):
        self.message_category = message_category
        self.user_id = user_id
        self.message_id = None
        self.message_number = None

    def save(self) -> int:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute(
            """INSERT INTO message (message_category, user_id, created_at, updated_at)
               VALUES (?, ?, ?, ?)""",
            (self.message_category, self.user_id, now, now))
        connection.commit()
        self.message_id = cursor.lastrowid
        self.message_number = Message.generate_message_number(
            self.message_category, self.message_id)
        cursor.execute(
            "UPDATE message SET message_number = ? WHERE message_id = ?",
            (self.message_number, self.message_id))
        connection.commit()
        return self.message_id

    def update_timestamp(self):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute(
            "UPDATE message SET updated_at = ? WHERE message_id = ?",
            (now, self.message_id))
        connection.commit()

    @staticmethod
    def get_user_messages(user_id: int) -> list:
        return cursor.execute(
            """SELECT message_id, message_number, message_category, created_at 
               FROM message WHERE user_id = ? ORDER BY created_at DESC""",
            (user_id,)).fetchall()

    @staticmethod
    def get_by_id(message_id: int) -> tuple | None:
        return cursor.execute(
            "SELECT * FROM message WHERE message_id = ?",
            (message_id,)).fetchone()
    
    @staticmethod
    def generate_message_number(category: str, message_id: int) -> str:
        prefix_map = {'pass': 'PASS', 'transport': 'TRANS', 'carry': 'CARRY'}
        prefix = prefix_map.get(category, 'REQ')
        date_str = datetime.now().strftime('%Y%m%d')
        return f"{prefix}-{date_str}-{message_id}"
    



class Person():
    def __init__(self, message_id: int, full_name: str,
                 passport: str, valid_from: str):
        self.message_id = message_id
        self.full_name = full_name
        self.passport = passport
        self.valid_from = valid_from

    def save(self):
        cursor.execute(
            """INSERT INTO person (message_id, full_name, passport, valid_from)
               VALUES (?, ?, ?, ?)""",
            (self.message_id, self.full_name, self.passport, self.valid_from))
        connection.commit()

    @staticmethod
    def get_by_message(message_id: int) -> list:
        return cursor.execute(
            "SELECT full_name, passport, valid_from FROM person WHERE message_id = ?",
            (message_id,)).fetchall()

    @staticmethod
    def delete_by_message(message_id: int):
        cursor.execute(
            "DELETE FROM person WHERE message_id = ?", (message_id,))
        connection.commit()


class TransportDetails():
    def __init__(self, message_id: int, vehicle_number: str,
                 vehicle_model: str, items_list: str):
        self.message_id = message_id
        self.vehicle_number = vehicle_number
        self.vehicle_model = vehicle_model
        self.items_list = items_list

    def save(self):
        cursor.execute(
            """INSERT INTO transport_details
               (message_id, vehicle_number, vehicle_model, items_list)
               VALUES (?, ?, ?, ?)""",
            (self.message_id, self.vehicle_number,
             self.vehicle_model, self.items_list))
        connection.commit()

    @staticmethod
    def get_by_message(message_id: int) -> tuple | None:
        return cursor.execute(
            """SELECT vehicle_number, vehicle_model, items_list
               FROM transport_details WHERE message_id = ?""",
            (message_id,)).fetchone()

    @staticmethod
    def delete_by_message(message_id: int):
        cursor.execute(
            "DELETE FROM transport_details WHERE message_id = ?", (message_id,))
        connection.commit()


class CarryDetails():
    def __init__(self, message_id: int, carry_type: str,
                 items_list: str, removal_date: str | None = None):
        self.message_id = message_id
        self.carry_type = carry_type
        self.items_list = items_list
        self.removal_date = removal_date

    def save(self):
        cursor.execute(
            """INSERT INTO carry_details
               (message_id, carry_type, items_list, removal_date)
               VALUES (?, ?, ?, ?)""",
            (self.message_id, self.carry_type,
             self.items_list, self.removal_date))
        connection.commit()

    @staticmethod
    def get_by_message(message_id: int) -> tuple | None:
        return cursor.execute(
            """SELECT carry_type, items_list, removal_date
               FROM carry_details WHERE message_id = ?""",
            (message_id,)).fetchone()

    @staticmethod
    def delete_by_message(message_id: int):
        cursor.execute(
            "DELETE FROM carry_details WHERE message_id = ?", (message_id,))
        connection.commit()

# ####################################





if __name__ == '__main__':
    pass