import tkinter as tk
from tkinter import messagebox
from db import db
from admin_panel import AdminPanel
from trainer_panel import TrainerPanel
from client_panel import ClientPanel
from theme import GREEN_THEME, FONTS, apply_theme_to_window, create_styled_button, create_styled_label

class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Авторизация — Фитнес-центр")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        apply_theme_to_window(self.root)
        self.create_widgets()

    def create_widgets(self):
        title_label = create_styled_label(self.root, "Фитнес-центр", 'title')
        title_label.pack(pady=20)

        input_frame = tk.Frame(self.root, bg=GREEN_THEME['bg_primary'])
        input_frame.pack(pady=10)

        login_label = create_styled_label(input_frame, "Логин:", 'body')
        login_label.pack(pady=5)

        self.login_entry = tk.Entry(input_frame, width=25, font=FONTS['body'], relief='solid', bd=1)
        self.login_entry.pack(pady=5)
        self.login_entry.focus()

        password_label = create_styled_label(input_frame, "Пароль:", 'body')
        password_label.pack(pady=5)

        self.password_entry = tk.Entry(input_frame, show="*", width=25, font=FONTS['body'], relief='solid', bd=1)
        self.password_entry.pack(pady=5)

        button_frame = tk.Frame(self.root, bg=GREEN_THEME['bg_primary'])
        button_frame.pack(pady=15)

        login_btn = create_styled_button(button_frame, "Войти", self.login, 'success', width=15)
        login_btn.pack()

        self.root.bind('<Return>', lambda e: self.login())

    def login(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get().strip()

        if not login:
            messagebox.showerror("Ошибка", "Введите логин")
            return

        if not password:
            messagebox.showerror("Ошибка", "Введите пароль")
            return

        if not db.connect():
            messagebox.showerror("Ошибка", "Нет подключения к базе данных")
            return

        role = db.check_user(login, password)

        if role == "Администратор":
            self._open_admin_panel(login)
        elif role == "Тренер":
            self._open_trainer_panel(login)
        elif role == "Клиент":
            self._open_client_panel(login)
        else:
            messagebox.showerror("Ошибка", "Неверный логин/пароль или нет доступа")

    def _open_admin_panel(self, login):
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT related_id FROM Users WHERE username = ?", (login,))
            result = cursor.fetchone()
            cursor.close()
            self.root.destroy()
            AdminPanel().run()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка получения данных администратора: {e}")

    def _open_trainer_panel(self, login):
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT related_id FROM Users WHERE username = ?", (login,))
            result = cursor.fetchone()
            cursor.close()
            if result and result[0]:
                trainer_id = result[0]
                self.root.destroy()
                TrainerPanel(trainer_id).run()
            else:
                messagebox.showerror("Ошибка", "Не удалось определить ID тренера")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка получения данных тренера: {e}")

    def _open_client_panel(self, login):
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT related_id FROM Users WHERE username = ?", (login,))
            result = cursor.fetchone()
            cursor.close()
            if result and result[0]:
                client_id = result[0]
                self.root.destroy()
                ClientPanel(client_id).run()
            else:
                messagebox.showerror("Ошибка", "Не удалось определить ID клиента")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка получения данных клиента: {e}")

    def run(self):
        self.root.mainloop()