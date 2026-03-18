# add_client_simple.py
# Простой скрипт для добавления клиента
from db import db

if not db.connect():
    print("Ошибка подключения к БД")
    exit()

try:
    cursor = db.connection.cursor()
    
    # Данные клиента (измените на нужные)
    full_name = "Новый Клиент"
    phone = "+7 (999) 000-00-00"
    email = "newclient@mail.ru"
    username = "newclient"
    password = "password123"
    
    # Создаем клиента
    cursor.execute("""
        INSERT INTO Clients (full_name, phone, email)
        OUTPUT INSERTED.client_id
        VALUES (?, ?, ?)
    """, (full_name, phone, email))
    
    result = cursor.fetchone()
    client_id = result[0] if result else None
    
    if not client_id:
        cursor.execute("SELECT SCOPE_IDENTITY()")
        client_id = cursor.fetchone()[0]
    
    # Создаем пользователя для входа
    cursor.execute("""
        INSERT INTO Users (username, password, role, related_id)
        VALUES (?, ?, ?, ?)
    """, (username, password, "Клиент", client_id))
    
    db.connection.commit()
    cursor.close()
    
    print(f"Клиент создан успешно!")
    print(f"Логин: {username}")
    print(f"Пароль: {password}")
    
except Exception as e:
    print(f"Ошибка: {e}")
    db.connection.rollback()
finally:
    db.close()




