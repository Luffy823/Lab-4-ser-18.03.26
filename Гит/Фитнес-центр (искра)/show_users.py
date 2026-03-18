# show_users.py
# Скрипт для просмотра пользователей в базе данных
from db import db

def show_users():
    if not db.connect():
        print("Ошибка подключения к БД")
        return
    
    try:
        cursor = db.connection.cursor()
        
        # Получаем всех пользователей
        cursor.execute("""
            SELECT username, password, role, related_id
            FROM Users
            ORDER BY role, username
        """)
        
        users = cursor.fetchall()
        cursor.close()
        
        if not users:
            print("Пользователи не найдены в базе данных")
            return
        
        print("\n" + "="*70)
        print("СПИСОК ПОЛЬЗОВАТЕЛЕЙ")
        print("="*70)
        
        admins = []
        trainers = []
        clients = []
        
        for user in users:
            username, password, role, related_id = user
            user_info = f"Логин: {username:<20} Пароль: {password:<15} Role: {role}"
            if related_id:
                user_info += f" (ID: {related_id})"
            
            if role == "Администратор":
                admins.append(user_info)
            elif role == "Тренер":
                trainers.append(user_info)
            elif role == "Клиент":
                clients.append(user_info)
        
        if admins:
            print("\n--- АДМИНИСТРАТОРЫ ---")
            for admin in admins:
                print(admin)
        
        if trainers:
            print("\n--- ТРЕНЕРЫ ---")
            for trainer in trainers:
                print(trainer)
        
        if clients:
            print("\n--- КЛИЕНТЫ ---")
            for client in clients:
                print(client)
        
        print("\n" + "="*70)
        print("\nДля входа используйте логин и пароль из списка выше.")
        
    except Exception as e:
        print(f"Ошибка получения пользователей: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    show_users()




