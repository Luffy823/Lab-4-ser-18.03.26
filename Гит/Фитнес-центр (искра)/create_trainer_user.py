# create_trainer_user.py
# Скрипт для создания тренера и пользователя для входа
from db import db

def create_trainer_with_user():
    if not db.connect():
        print("Ошибка подключения к БД")
        return
    
    try:
        cursor = db.connection.cursor()
        
        # Данные тренера
        full_name = "Иванов Иван Иванович"
        phone = "+7 (999) 123-45-67"
        email = "trainer1@fitness.ru"
        cert = "CERT-001"
        rating = 4.5
        spec = "Йога"
        
        # Сначала создаем тренера и получаем ID
        cursor.execute("""
            INSERT INTO Trainers (full_name, phone, email, certificate_number, rating, specialization_trainer)
            OUTPUT INSERTED.trainer_id
            VALUES (?, ?, ?, ?, ?, ?)
        """, (full_name, phone, email, cert, rating, spec))
        
        # Получаем ID созданного тренера
        result = cursor.fetchone()
        if result:
            trainer_id = result[0]
        else:
            # Альтернативный способ для старых версий SQL Server
            cursor.execute("SELECT SCOPE_IDENTITY()")
            trainer_id = cursor.fetchone()[0]
        
        # Создаем пользователя для входа
        username = "trainer1"
        password = "trainer123"
        role = "Тренер"
        
        cursor.execute("""
            INSERT INTO Users (username, password, role, related_id)
            VALUES (?, ?, ?, ?)
        """, (username, password, role, trainer_id))
        
        db.connection.commit()
        cursor.close()
        
        print(f"\nТренер успешно создан!")
        print(f"  ФИО: {full_name}")
        print(f"  Логин: {username}")
        print(f"  Пароль: {password}")
        print(f"  ID тренера: {trainer_id}")
        print(f"\nТеперь вы можете войти в систему с этими данными!")
        
    except Exception as e:
        print(f"Ошибка создания тренера: {e}")
        db.connection.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_trainer_with_user()

