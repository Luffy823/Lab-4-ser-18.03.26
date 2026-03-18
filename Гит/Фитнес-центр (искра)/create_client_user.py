# create_client_user.py
# Скрипт для создания клиента и пользователя для входа
from db import db

def create_client_with_user():
    """Создание клиента и пользователя для входа в систему"""
    if not db.connect():
        print("Ошибка подключения к БД")
        return
    
    try:
        cursor = db.connection.cursor()
        
        # Данные клиента
        full_name = "Петров Петр Петрович"
        phone = "+7 (999) 765-43-21"
        email = "client2@mail.ru"
        
        # Сначала создаем клиента и получаем ID
        cursor.execute("""
            INSERT INTO Clients (full_name, phone, email)
            OUTPUT INSERTED.client_id
            VALUES (?, ?, ?)
        """, (full_name, phone, email))
        
        # Получаем ID созданного клиента
        result = cursor.fetchone()
        if result:
            client_id = result[0]
        else:
            # Альтернативный способ для старых версий SQL Server
            cursor.execute("SELECT SCOPE_IDENTITY()")
            client_id = cursor.fetchone()[0]
        
        # Создаем пользователя для входа
        username = "client2"
        password = "client123"
        role = "Клиент"
        
        cursor.execute("""
            INSERT INTO Users (username, password, role, related_id)
            VALUES (?, ?, ?, ?)
        """, (username, password, role, client_id))
        
        db.connection.commit()
        cursor.close()
        
        print(f"\nКлиент успешно создан!")
        print(f"  ФИО: {full_name}")
        print(f"  Телефон: {phone}")
        print(f"  Email: {email}")
        print(f"  Логин: {username}")
        print(f"  Пароль: {password}")
        print(f"  ID клиента: {client_id}")
        print(f"\nТеперь вы можете войти в систему с этими данными!")
        
    except Exception as e:
        print(f"Ошибка создания клиента: {e}")
        db.connection.rollback()
    finally:
        db.close()

def create_multiple_clients():
    """Создание нескольких клиентов для тестирования"""
    clients_data = [
        {
            "full_name": "Сидоров Сидор Сидорович",
            "phone": "+7 (999) 111-22-33",
            "email": "sidorov@mail.ru",
            "username": "sidorov",
            "password": "sidor123"
        },
        {
            "full_name": "Козлова Анна Сергеевна",
            "phone": "+7 (999) 222-33-44",
            "email": "kozlovа@mail.ru",
            "username": "kozlovа",
            "password": "kozlov123"
        },
        {
            "full_name": "Михайлов Михаил Михайлович",
            "phone": "+7 (999) 333-44-55",
            "email": "mihailov@mail.ru",
            "username": "mihailov",
            "password": "mihail123"
        }
    ]
    
    if not db.connect():
        print("Ошибка подключения к БД")
        return
    
    try:
        cursor = db.connection.cursor()
        created_count = 0
        
        for client_data in clients_data:
            try:
                # Создаем клиента
                cursor.execute("""
                    INSERT INTO Clients (full_name, phone, email)
                    OUTPUT INSERTED.client_id
                    VALUES (?, ?, ?)
                """, (client_data["full_name"], client_data["phone"], client_data["email"]))
                
                result = cursor.fetchone()
                if result:
                    client_id = result[0]
                else:
                    cursor.execute("SELECT SCOPE_IDENTITY()")
                    client_id = cursor.fetchone()[0]
                
                # Создаем пользователя
                cursor.execute("""
                    INSERT INTO Users (username, password, role, related_id)
                    VALUES (?, ?, ?, ?)
                """, (client_data["username"], client_data["password"], "Клиент", client_id))
                
                created_count += 1
                print(f"Создан клиент: {client_data['full_name']} (логин: {client_data['username']})")
                
            except Exception as e:
                print(f"Ошибка при создании клиента {client_data['full_name']}: {e}")
                continue
        
        db.connection.commit()
        cursor.close()
        
        print(f"\nВсего создано клиентов: {created_count}")
        
    except Exception as e:
        print(f"Ошибка: {e}")
        db.connection.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Выберите действие:")
    print("1 - Создать одного клиента")
    print("2 - Создать несколько клиентов для тестирования")
    
    choice = input("\nВведите номер (1 или 2): ").strip()
    
    if choice == "1":
        create_client_with_user()
    elif choice == "2":
        create_multiple_clients()
    else:
        print("Неверный выбор. Создаю одного клиента по умолчанию...")
        create_client_with_user()




