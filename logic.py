import sqlite3
from config import DATABASE
import datetime


class DB_Manager:
    def __init__(self, database):
        self.database = database

    def create_tables(self):
        print("--- create_tables метод вызван ---")
        conn = sqlite3.connect(self.database)
        conn.execute("PRAGMA foreign_keys = ON") 
        with conn:
            #Часто задаваемые вопросы
            conn.execute("""
        DROP TABLE IF EXISTS faqs;
    """)
            conn.execute('''CREATE TABLE faqs (
                        id INTEGER PRIMARY KEY,
                        category TEXT NOT NULL,
                        question TEXT NOT NULL,
                        answer TEXT NOT NULL
                        ); 
                        ''')
            
            faqs_data = [
                (1, "PRODUCT", "Как оформить заказ?", "Для оформления заказа, пожалуйста, выберите интересующий вас товар и нажмите кнопку 'Добавить в корзину', затем перейдите в корзину и следуйте инструкциям для завершения покупки." ),
                (2, "STATUS", "Как узнать статус моего заказа?", "Вы можете узнать статус вашего заказа, войдя в свой аккаунт на нашем сайте и перейдя в раздел 'Мои заказы'. Там будет указан текущий статус вашего заказа."),
                (3, "PRODUCT", "Как отменить заказ?", "Если вы хотите отменить заказ, пожалуйста, свяжитесь с нашей службой поддержки как можно скорее. Мы постараемся помочь вам с отменой заказа до его отправки."),
                (4, "PRODUCT", "Что делать, если товар пришел поврежденным?", "При получении поврежденного товара, пожалуйста, сразу свяжитесь с нашей службой поддержки и предоставьте фотографии повреждений. Мы поможем вам с обменом или возвратом товара."),
                (5, "SUPPORT", "Как связаться с вашей технической поддержкой?", "Вы можете связаться с нашей технической поддержкой через телефон на нашем сайте или написать нам в чат-бота."),
                (6, "INFO", "Как узнать информацию о доставке?", "Информацию о доставке вы можете найти на странице оформления заказа на нашем сайте. Там указаны доступные способы доставки и сроки.")
            ]
            conn.executemany("INSERT INTO faqs VALUES (?, ?, ?, ?)", faqs_data)
            #Заявки в тех поддержку
            conn.execute("""
        DROP TABLE IF EXISTS tickets;
    """)
            conn.execute("""
        CREATE TABLE tickets (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL, 
            department TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
    """)
            tickets_data = [
        (101, 12345, 'PROGRAMMERS', 'Не могу зайти в личный кабинет.', 'OPEN', '2023-10-25 10:00:00'),
        (102, 67890, 'SALES', 'Товар пришел поврежденным.', 'OPEN', '2023-10-25 11:30:00'),
        (103, 12345, 'PROGRAMMERS', 'Оплата не проходит, выдает ошибку 500.', 'OPEN', '2023-10-25 12:45:00'),
        (104, 11223, 'SALES', 'Хочу изменить адрес доставки заказа 555.', 'CLOSED', '2023-10-26 09:00:00'),
        (105, 67890, 'SALES', 'Вопрос по комплектации товара.', 'OPEN', '2023-10-26 14:00:00'),
        (106, 99887, 'PROGRAMMERS', 'Ссылка для сброса пароля не работает.', 'CLOSED', '2023-10-26 15:30:00'),
            ]
            conn.executemany("INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?)", tickets_data)
        
        conn.commit()
        conn.close()

    def executemany(self, sql, data):
        conn = None
        current_result = None # Используем другое имя для ясности
        try:
            conn = sqlite3.connect(self.database)
            cursor = conn.cursor()
            
            print(f"DEBUG DB: executemany - SQL: {sql}")
            print(f"DEBUG DB: executemany - Data type: {type(data)}, value: {data}")

            if isinstance(data, list) and all(isinstance(item, tuple) for item in data):
                cursor.executemany(sql, data)
                print("DEBUG DB: executemany - Using executemany for list of tuples.")
            else:
                cursor.execute(sql, data)
                print("DEBUG DB: executemany - Using execute for single tuple.")
            
            conn.commit() 
            
            # ОТЛАДКА: Что вернули cursor после commit
            print(f"DEBUG DB: executemany - cursor.lastrowid after commit: {cursor.lastrowid}")
            print(f"DEBUG DB: executemany - cursor.rowcount after commit: {cursor.rowcount}")
            print(f"DEBUG DB: executemany - SQL starts with INSERT? {sql.strip().upper().startswith('INSERT')}")

            if sql.strip().upper().startswith("INSERT"):
                current_result = cursor.lastrowid # ПРИСВАИВАЕМ ЗДЕСЬ
            elif sql.strip().upper().startswith("UPDATE") or sql.strip().upper().startswith("DELETE"):
                current_result = cursor.rowcount
            # else: current_result останется None, как и инициализировали, если запрос не INSERT/UPDATE/DELETE

        except sqlite3.Error as e:
            print(f"КРИТИЧЕСКАЯ ОШИБКА DB_Manager: в executemany: {e}")
            if conn:
                conn.rollback() 
            current_result = None # В случае ошибки тоже сбрасываем результат
        finally:
            if conn:
                conn.close()
            # ОТЛАДКА: Посмотрим, что возвращаем
            print(f"DEBUG DB: executemany - FINAL Returning result: {current_result}") 
            return current_result
        
    def __select_data(self, sql, data=tuple()): # data=tuple() чтобы можно было вызывать без параметров
        conn = None # Инициализируем conn на случай ошибки до соединения
        try:
            conn = sqlite3.connect(self.database)
            cursor = conn.cursor() # Используем cursor для выполнения и получения результатов
            cursor.execute(sql, data)
            return cursor.fetchall() # Возвращаем все найденные строки
        except sqlite3.Error as e:
            print(f"ОШИБКА DB_Manager: в __select_data: {e}")
            return [] # Возвращаем пустой список при ошибке, чтобы код, который его вызывает, не упал
        finally:
            if conn: # Убеждаемся, что соединение существует, прежде чем пытаться его закрыть
                conn.close()

    #1Проблемы программистов
    def problem(self):
        sql = 'SELECT id, user_id, description FROM tickets WHERE department = "PROGRAMMERS" AND status = "OPEN"'
        return self.__select_data(sql)
    
    #2Статистика по FAQ
    def statuk(self):
        sql = 'SELECT COUNT(*) FROM faqs WHERE category = "PRODUCT"'
        return self.__select_data(sql)
    
    #3Самый загруженный отдел
    def zag_otdel(self):
        sql = "SELECT department, COUNT(id) AS open_ticket_count FROM tickets WHERE status = 'OPEN' GROUP BY department ORDER BY open_ticket_count DESC LIMIT 1;"
        return self.__select_data(sql)
    
    #4 Закрыть заявки по айди
    def close_ticket(self, ticket_id):
        sql = "UPDATE tickets SET status = 'CLOSED' WHERE id = ?"
        rows_affected = self.executemany(sql, (ticket_id,))
        return rows_affected > 0 # Возвращаем True, если заявка была закрыта
    
    #5 Добавляем новый фак
    def add_faq(self, category, question, answer):
        sql = "INSERT INTO faqs (category, question, answer) VALUES (?, ?, ?)"
        new_id = self.executemany(sql, (category, question, answer,))
        return new_id 
    #6Посик по ключ значению
    def search(self, keyword):
        search_p = f'%{keyword}%'
        sql = 'SELECT id, description FROM tickets WHERE description LIKE ?'
        return self.__select_data(sql, (search_p))
    #7Получаем категорию из фак
    def get_category(self):
        sql = 'SELECT DISTINCT category FROM faqs'
        result =  self.__select_data(sql)
        return [r[0] for r in result]
    #8Получает все вопросы и ответы из фак
    def get_faqs_by_category(self, category_name):
        sql = 'SELECT question, answer FROM faqs WHERE category = ?'
        return self.__select_data(sql, (category_name,))
    #
    def create_ticket(self, user_id, department, description):
        status = 'OPEN'
        created_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        sql="INSERT INTO tickets (user_id, department, description, status, created_at) VALUES (?, ?, ?, ?, ?)"
        ticket_id = self.executemany(sql, (user_id, department, description, status, created_at))
        return ticket_id # Вернет ID новой записи или None в случае ошибки
    
if __name__ == '__main__':
    manager = DB_Manager(DATABASE)
    manager.create_tables()