import pyodbc

class Database:
    def __init__(self):
        self.connection_string = (
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=(local);"
            "DATABASE=FitnessCenter_New;"
            "Trusted_Connection=yes;"
        )
        self.connection = None

    def connect(self):
        try:
            self.connection = pyodbc.connect(self.connection_string)
            print("Успешное подключение к БД!")
            return True
        except Exception as e:
            print(f"Ошибка подключения: {e}")
            return False

    def check_user(self, username, password):
        try:
            cursor = self.connection.cursor()
            query = "SELECT role FROM Users WHERE username = ? AND password = ?"
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
            cursor.close()
            return user[0] if user else None
        except Exception as e:
            print(f"Ошибка авторизации: {e}")
            return None

    def get_all_clients(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT client_id, full_name, phone, email,
                       CONVERT(VARCHAR, registration_date, 104)
                FROM Clients ORDER BY registration_date DESC
            """)
            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка загрузки клиентов: {e}")
            return []

    def get_all_trainers(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT trainer_id, full_name, phone, email,
                       CONVERT(VARCHAR, hire_date, 104),
                       ISNULL(certificate_number, 'Нет'),
                       ISNULL(CAST(rating AS VARCHAR(10)), 'Нет'),
                       ISNULL(specialization_trainer, 'Не указана')
                FROM Trainers ORDER BY hire_date DESC
            """)
            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка загрузки тренеров: {e}")
            return []

    def get_client_by_id(self, client_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "SELECT client_id, full_name, phone, email FROM Clients WHERE client_id = ?",
                (client_id,)
            )
            return cursor.fetchone()
        except Exception as e:
            print(f"Ошибка получения клиента: {e}")
            return None

    def get_trainer_by_id(self, trainer_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT trainer_id, full_name, phone, email, certificate_number, rating, specialization_trainer
                FROM Trainers WHERE trainer_id = ?
            """, (trainer_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Ошибка получения тренера: {e}")
            return None

    def add_client(self, full_name, phone, email):
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO Clients (full_name, phone, email) VALUES (?, ?, ?)",
                (full_name, phone, email)
            )
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка добавления клиента: {e}")
            return False

    def update_client(self, client_id, full_name, phone, email):
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "UPDATE Clients SET full_name = ?, phone = ?, email = ? WHERE client_id = ?",
                (full_name, phone, email, client_id)
            )
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка обновления клиента: {e}")
            return False

    def add_trainer(self, full_name, phone, email, cert, rating, spec):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO Trainers (full_name, phone, email, certificate_number, rating, specialization_trainer)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (full_name, phone, email, cert, rating, spec))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка добавления тренера: {e}")
            return False

    def update_trainer(self, trainer_id, full_name, phone, email, cert, rating, spec):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE Trainers
                SET full_name = ?, phone = ?, email = ?, certificate_number = ?, rating = ?, specialization_trainer = ?
                WHERE trainer_id = ?
            """, (full_name, phone, email, cert, rating, spec, trainer_id))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка обновления тренера: {e}")
            return False

    def get_all_classes(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT gc.class_id, gc.name, t.full_name, gc.day_of_week, gc.start_time, gc.end_time,
                       gc.max_participants, gc.difficulty_level
                FROM GroupClasses gc
                JOIN Trainers t ON gc.trainer_id = t.trainer_id
                ORDER BY CASE gc.day_of_week
                    WHEN 'Понедельник' THEN 1
                    WHEN 'Вторник' THEN 2
                    WHEN 'Среда' THEN 3
                    WHEN 'Четверг' THEN 4
                    WHEN 'Пятница' THEN 5
                    WHEN 'Суббота' THEN 6
                    WHEN 'Воскресенье' THEN 7
                END, gc.start_time
            """)
            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка загрузки занятий: {e}")
            return []

    def get_classes_by_trainer_id(self, trainer_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT gc.class_id, gc.name, t.full_name, gc.day_of_week, gc.start_time, gc.end_time,
                       gc.max_participants, gc.difficulty_level
                FROM GroupClasses gc
                JOIN Trainers t ON gc.trainer_id = t.trainer_id
                WHERE gc.trainer_id = ?
                ORDER BY CASE gc.day_of_week
                    WHEN 'Понедельник' THEN 1
                    WHEN 'Вторник' THEN 2
                    WHEN 'Среда' THEN 3
                    WHEN 'Четверг' THEN 4
                    WHEN 'Пятница' THEN 5
                    WHEN 'Суббота' THEN 6
                    WHEN 'Воскресенье' THEN 7
                END, gc.start_time
            """, (trainer_id,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка загрузки занятий тренера: {e}")
            return []

    def get_class_by_id(self, class_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT gc.class_id, gc.name, gc.trainer_id, t.full_name, gc.day_of_week, gc.start_time, gc.end_time,
                       gc.max_participants, gc.difficulty_level
                FROM GroupClasses gc
                JOIN Trainers t ON gc.trainer_id = t.trainer_id
                WHERE gc.class_id = ?
            """, (class_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Ошибка получения занятия: {e}")
            return None

    def add_class(self, name, trainer_id, day_of_week, start_time, end_time, max_participants, difficulty_level):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO GroupClasses (name, trainer_id, day_of_week, start_time, end_time, max_participants, difficulty_level)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (name, trainer_id, day_of_week, start_time, end_time, max_participants, difficulty_level))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка добавления занятия: {e}")
            return False

    def update_class(self, class_id, name, trainer_id, day_of_week, start_time, end_time, max_participants, difficulty_level):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE GroupClasses
                SET name = ?, trainer_id = ?, day_of_week = ?, start_time = ?, end_time = ?, max_participants = ?, difficulty_level = ?
                WHERE class_id = ?
            """, (name, trainer_id, day_of_week, start_time, end_time, max_participants, difficulty_level, class_id))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка обновления занятия: {e}")
            return False

    def get_all_subscriptions(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT s.subscription_id, c.full_name, st.type_name, s.start_date, s.end_date, s.is_active
                FROM Subscriptions s
                JOIN Clients c ON s.client_id = c.client_id
                JOIN SubscriptionTypes st ON s.type_id = st.type_id
                ORDER BY s.start_date DESC
            """)
            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка загрузки абонементов: {e}")
            return []

    def get_subscription_by_id(self, subscription_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT s.subscription_id, s.client_id, c.full_name, st.type_name, s.start_date, s.end_date, s.is_active
                FROM Subscriptions s
                JOIN Clients c ON s.client_id = c.client_id
                JOIN SubscriptionTypes st ON s.type_id = st.type_id
                WHERE s.subscription_id = ?
            """, (subscription_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Ошибка получения абонемента: {e}")
            return None

    def add_subscription(self, client_id, type_id, start_date, end_date, is_active=1):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO Subscriptions (client_id, type_id, start_date, end_date, is_active)
                VALUES (?, ?, ?, ?, ?)
            """, (client_id, type_id, start_date, end_date, is_active))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка добавления абонемента: {e}")
            return False

    def update_subscription(self, subscription_id, client_id, type_id, start_date, end_date, is_active):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE Subscriptions
                SET client_id = ?, type_id = ?, start_date = ?, end_date = ?, is_active = ?
                WHERE subscription_id = ?
            """, (client_id, type_id, start_date, end_date, is_active, subscription_id))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка обновления абонемента: {e}")
            return False

    def get_all_visits(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT v.visit_id, c.full_name, gc.name, t.full_name, v.visit_date, v.status, v.notes
                FROM Visits v
                JOIN Clients c ON v.client_id = c.client_id
                JOIN GroupClasses gc ON v.class_id = gc.class_id
                JOIN Trainers t ON gc.trainer_id = t.trainer_id
                ORDER BY v.visit_date DESC
            """)
            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка загрузки посещений: {e}")
            return []

    def get_visit_by_id(self, visit_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT v.visit_id, v.client_id, c.full_name, v.class_id, gc.name, t.full_name, v.visit_date, v.status, v.notes
                FROM Visits v
                JOIN Clients c ON v.client_id = c.client_id
                JOIN GroupClasses gc ON v.class_id = gc.class_id
                JOIN Trainers t ON gc.trainer_id = t.trainer_id
                WHERE v.visit_id = ?
            """, (visit_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Ошибка получения посещения: {e}")
            return None

    def add_visit(self, client_id, class_id, visit_date, status, notes="Без комментариев"):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO Visits (client_id, class_id, visit_date, status, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (client_id, class_id, visit_date, status, notes))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка добавления посещения: {e}")
            return False

    def update_visit(self, visit_id, client_id, class_id, visit_date, status, notes):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE Visits
                SET client_id = ?, class_id = ?, visit_date = ?, status = ?, notes = ?
                WHERE visit_id = ?
            """, (client_id, class_id, visit_date, status, notes, visit_id))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка обновления посещения: {e}")
            return False

    def get_registrations_for_class(self, class_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT r.registration_id, c.full_name, r.registration_date, r.is_active
                FROM Registrations r
                JOIN Clients c ON r.client_id = c.client_id
                WHERE r.class_id = ? AND r.is_active = 1
                ORDER BY r.registration_date DESC
            """, (class_id,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка загрузки записей: {e}")
            return []

    def add_registration(self, client_id, class_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO Registrations (client_id, class_id, registration_date, is_active)
                VALUES (?, ?, GETDATE(), 1)
            """, (client_id, class_id))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка записи на занятие: {e}")
            return False

    def cancel_registration(self, registration_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE Registrations SET is_active = 0 WHERE registration_id = ?
            """, (registration_id,))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Ошибка отмены записи: {e}")
            return False

    def get_all_trainer_names(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT DISTINCT full_name FROM Trainers ORDER BY full_name")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Ошибка получения тренеров: {e}")
            return []

    def get_all_days_of_week(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT DISTINCT day_of_week FROM GroupClasses ORDER BY day_of_week")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Ошибка получения дней недели: {e}")
            return []

    def get_all_difficulty_levels(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT DISTINCT difficulty_level FROM GroupClasses ORDER BY difficulty_level")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Ошибка получения уровней сложности: {e}")
            return []

    def get_all_subscription_types(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT DISTINCT type_name FROM SubscriptionTypes ORDER BY type_name")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Ошибка получения типов абонементов: {e}")
            return []

    def get_all_client_names(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT DISTINCT full_name FROM Clients ORDER BY full_name")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Ошибка получения клиентов: {e}")
            return []

    def delete_client(self, client_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM Clients WHERE client_id = ?", (client_id,))
            self.connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Ошибка удаления клиента: {e}")
            return False

    def delete_trainer(self, trainer_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM Trainers WHERE trainer_id = ?", (trainer_id,))
            self.connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Ошибка удаления тренера: {e}")
            return False

    def delete_class(self, class_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM GroupClasses WHERE class_id = ?", (class_id,))
            self.connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Ошибка удаления занятия: {e}")
            return False

    def delete_subscription(self, subscription_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM Subscriptions WHERE subscription_id = ?", (subscription_id,))
            self.connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Ошибка удаления абонемента: {e}")
            return False

    def close(self):
        if self.connection:
            self.connection.close()

db = Database()