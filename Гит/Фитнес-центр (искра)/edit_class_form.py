import tkinter as tk
from tkinter import ttk, messagebox
from db import db

class EditClassForm:
    def __init__(self, parent, callback, class_id):
        self.window = tk.Toplevel(parent)
        self.window.title("Редактирование занятия")
        self.window.geometry("500x400")
        self.callback = callback
        self.class_id = class_id

        self.trainers = {}

        self.create_form()
        self.load_trainers()
        self.load_class_data()

    def create_form(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        tk.Label(main_frame, text="Редактирование занятия", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

        fields = [
            ("Название *:", "name", "entry"),
            ("Тренер *:", "trainer", "combobox"),
            ("День недели *:", "day_of_week", "combobox"),
            ("Время начала *:", "start_time", "entry"),
            ("Время окончания *:", "end_time", "entry"),
            ("Макс. количество участников *:", "max_participants", "entry"),
            ("Уровень сложности:", "difficulty_level", "entry")
        ]

        self.entries = {}
        self.comboboxes = {}

        for i, (label, name, field_type) in enumerate(fields, 1):
            tk.Label(main_frame, text=label).grid(row=i, column=0, sticky="w", pady=5)
            if field_type == "entry":
                entry = tk.Entry(main_frame, width=30)
                entry.grid(row=i, column=1, pady=5, padx=10, sticky="w")
                self.entries[name] = entry
            elif field_type == "combobox":
                combobox = ttk.Combobox(main_frame, width=27, state="readonly")
                combobox.grid(row=i, column=1, pady=5, padx=10, sticky="w")
                self.comboboxes[name] = combobox
        tk.Label(main_frame, text="* - обязательные поля", font=("Arial", 9, "italic")).grid(row=8, column=0, columnspan=2, sticky="w", pady=10)
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=9, column=0, columnspan=2, pady=20)

        tk.Button(button_frame, text="Сохранить", command=self.save_class, bg="lightgreen", width=12).pack(side="left", padx=10)
        tk.Button(button_frame, text="Отмена", command=self.window.destroy, bg="lightcoral", width=12).pack(side="left", padx=10)

    def load_trainers(self):
        try:
            trainers = db.get_all_trainers()
            trainer_names = [f"{t[1]}" for t in trainers]
            self.trainers = {f"{t[1]}": t[0] for t in trainers}
            self.comboboxes['trainer']['values'] = trainer_names
            if trainer_names:
                self.comboboxes['trainer'].set(trainer_names[0])
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить тренеров: {e}")

    def load_class_data(self):
        class_data = db.get_class_by_id(self.class_id)
        if not class_data:
            messagebox.showerror("Ошибка", "Не удалось загрузить данные занятия")
            self.window.destroy()
            return
        self.entries['name'].insert(0, class_data[1])
        trainer_name = class_data[3]
        self.comboboxes['trainer'].set(trainer_name)
        self.entries['day_of_week'].insert(0, class_data[4])
        self.entries['start_time'].insert(0, class_data[5])
        self.entries['end_time'].insert(0, class_data[6])
        self.entries['max_participants'].insert(0, class_data[7])
        self.entries['difficulty_level'].insert(0, class_data[8])

    def save_class(self):
        if not self.entries['name'].get().strip():
            messagebox.showerror("Ошибка", "Введите название занятия")
            return

        if not self.comboboxes['trainer'].get():
            messagebox.showerror("Ошибка", "Выберите тренера")
            return

        if not self.entries['day_of_week'].get().strip():
            messagebox.showerror("Ошибка", "Введите день недели")
            return

        if not self.entries['start_time'].get().strip():
            messagebox.showerror("Ошибка", "Введите время начала")
            return

        if not self.entries['end_time'].get().strip():
            messagebox.showerror("Ошибка", "Введите время окончания")
            return

        try:
            max_participants = int(self.entries['max_participants'].get().strip())
        except ValueError:
            messagebox.showerror("Ошибка", "Макс. количество участников должно быть числом")
            return

        data = (
            self.entries['name'].get().strip(),
            self.trainers.get(self.comboboxes['trainer'].get()),
            self.entries['day_of_week'].get().strip(),
            self.entries['start_time'].get().strip(),
            self.entries['end_time'].get().strip(),
            max_participants,
            self.entries['difficulty_level'].get().strip() or "Средний"
        )

        if db.update_class(self.class_id, *data):
            messagebox.showinfo("Успех", "Данные занятия успешно обновлены")
            self.window.destroy()
            self.callback()
        else:
            messagebox.showerror("Ошибка", "Не удалось обновить данные занятия")