import tkinter as tk
from tkinter import messagebox
from db import db

class EditTrainerForm:
    def __init__(self, parent, callback, trainer_id):
        self.window = tk.Toplevel(parent)
        self.window.title("Редактирование тренера")
        self.window.geometry("500x400")
        self.callback = callback
        self.trainer_id = trainer_id

        self.create_form()
        self.load_trainer_data()

    def create_form(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        tk.Label(main_frame, text="Редактирование тренера", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

        fields = [
            ("ФИО *:", "fio", "entry"),
            ("Телефон *:", "phone", "entry"),
            ("Email:", "email", "entry"),
            ("Сертификат:", "cert", "entry"),
            ("Рейтинг (1.0 - 5.0):", "rating", "entry"),
            ("Специализация:", "spec", "entry")
        ]

        self.entries = {}

        for i, (label, name, field_type) in enumerate(fields, 1):
            tk.Label(main_frame, text=label).grid(row=i, column=0, sticky="w", pady=5)
            entry = tk.Entry(main_frame, width=30)
            entry.grid(row=i, column=1, pady=5, padx=10, sticky="w")
            self.entries[name] = entry
        tk.Label(main_frame, text="* - обязательные поля", font=("Arial", 9, "italic")).grid(row=7, column=0, columnspan=2, sticky="w", pady=10)
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=8, column=0, columnspan=2, pady=20)

        tk.Button(button_frame, text="Сохранить", command=self.save_trainer, bg="lightgreen", width=12).pack(side="left", padx=10)
        tk.Button(button_frame, text="Отмена", command=self.window.destroy, bg="lightcoral", width=12).pack(side="left", padx=10)

    def load_trainer_data(self):
        trainer = db.get_trainer_by_id(self.trainer_id)

        if not trainer:
            messagebox.showerror("Ошибка", "Не удалось загрузить данные тренера")
            self.window.destroy()
            return
        self.entries['fio'].insert(0, trainer[1] or "")
        self.entries['phone'].insert(0, trainer[2] or "")
        self.entries['email'].insert(0, trainer[3] or "")
        self.entries['cert'].insert(0, trainer[4] or "")
        if trainer[5] is not None:
            self.entries['rating'].insert(0, str(trainer[5]))
        self.entries['spec'].insert(0, trainer[6] or "")

    def save_trainer(self):
        if not self.entries['fio'].get().strip():
            messagebox.showerror("Ошибка", "Введите ФИО тренера")
            return

        if not self.entries['phone'].get().strip():
            messagebox.showerror("Ошибка", "Введите телефон тренера")
            return

        rating_str = self.entries['rating'].get().strip()
        rating = None
        if rating_str:
            try:
                rating = float(rating_str)
                if not (1.0 <= rating <= 5.0):
                    raise ValueError
            except ValueError:
                messagebox.showerror("Ошибка", "Рейтинг должен быть числом от 1.0 до 5.0")
                return

        data = (
            self.entries['fio'].get().strip(),
            self.entries['phone'].get().strip(),
            self.entries['email'].get().strip() or None,
            self.entries['cert'].get().strip() or None,
            rating,
            self.entries['spec'].get().strip() or None
        )

        if db.update_trainer(self.trainer_id, *data):
            messagebox.showinfo("Успех", "Данные тренера успешно обновлены")
            self.window.destroy()
            self.callback()
        else:
            messagebox.showerror("Ошибка", "Не удалось обновить данные тренера")
