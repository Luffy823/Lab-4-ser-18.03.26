import tkinter as tk
from tkinter import messagebox
from db import db
from theme import GREEN_THEME, FONTS, apply_theme_to_window, create_styled_button, create_styled_label
from utils import validate_required_field, validate_email, validate_phone, show_error, show_success

class EditClientForm:
    def __init__(self, parent, callback, client_id):
        self.window = tk.Toplevel(parent)
        self.window.title("Редактирование клиента")
        self.window.geometry("500x300")
        self.window.resizable(False, False)
        self.callback = callback
        self.client_id = client_id
        apply_theme_to_window(self.window)
        self.create_form()
        self.load_client_data()

    def create_form(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20, bg=GREEN_THEME['bg_primary'])
        main_frame.pack(fill="both", expand=True)
        title_label = create_styled_label(main_frame, "Редактирование клиента", 'subheading')
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        fields = [
            ("ФИО *:", "fio", "entry"),
            ("Телефон *:", "phone", "entry"),
            ("Email:", "email", "entry")
        ]
        self.entries = {}
        for i, (label, name, field_type) in enumerate(fields, 1):
            field_label = create_styled_label(main_frame, label, 'body')
            field_label.grid(row=i, column=0, sticky="w", pady=5)
            entry = tk.Entry(main_frame, width=30, font=FONTS['body'], relief='solid', bd=1)
            entry.grid(row=i, column=1, pady=5, padx=10, sticky="w")
            self.entries[name] = entry
        hint_label = create_styled_label(main_frame, "* - обязательные поля", 'small')
        hint_label.grid(row=4, column=0, columnspan=2, sticky="w", pady=10)
        button_frame = tk.Frame(main_frame, bg=GREEN_THEME['bg_primary'])
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)

        create_styled_button(
            button_frame,
            "Сохранить",
            self.save_client,
            'success',
            width=12
        ).pack(side="left", padx=10)
        
        create_styled_button(
            button_frame,
            "Отмена",
            self.window.destroy,
            'danger',
            width=12
        ).pack(side="left", padx=10)

    def load_client_data(self):
        client = db.get_client_by_id(self.client_id)
        if not client:
            messagebox.showerror("Ошибка", "Не удалось загрузить данные клиента")
            self.window.destroy()
            return
        self.entries['fio'].insert(0, client[1] or "")
        self.entries['phone'].insert(0, client[2] or "")
        self.entries['email'].insert(0, client[3] or "")

    def save_client(self):
        fio = self.entries['fio'].get().strip()
        is_valid, error = validate_required_field(fio, "ФИО")
        if not is_valid:
            show_error(error)
            return
        phone = self.entries['phone'].get().strip()
        is_valid, error = validate_required_field(phone, "Телефон")
        if not is_valid:
            show_error(error)
            return
        if not validate_phone(phone):
            show_error("Некорректный формат телефона")
            return
        email = self.entries['email'].get().strip()
        if email and not validate_email(email):
            show_error("Некорректный формат email")
            return
        data = (fio, phone, email or None)

        if db.update_client(self.client_id, *data):
            show_success("Данные клиента успешно обновлены")
            self.window.destroy()
            self.callback()
        else:
            show_error("Не удалось обновить данные клиента")
