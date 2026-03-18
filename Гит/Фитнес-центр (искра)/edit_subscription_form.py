import tkinter as tk
from tkinter import ttk, messagebox
from db import db

class EditSubscriptionForm:
    def __init__(self, parent, callback, subscription_id):
        self.window = tk.Toplevel(parent)
        self.window.title("Редактирование абонемента")
        self.window.geometry("500x400")
        self.callback = callback
        self.subscription_id = subscription_id

        self.clients = {}
        self.types = {}
        self.is_active_var = tk.IntVar()

        self.create_form()
        self.load_data()
        self.load_subscription_data()

    def create_form(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        tk.Label(main_frame, text="Редактирование абонемента", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

        fields = [
            ("Клиент *:", "client", "combobox"),
            ("Тип абонемента *:", "type", "combobox"),
            ("Дата начала *:", "start_date", "entry"),
            ("Дата окончания *:", "end_date", "entry"),
            ("Активен:", "is_active", "checkbox")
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
            elif field_type == "checkbox":
                checkbox = tk.Checkbutton(main_frame, variable=self.is_active_var)
                checkbox.grid(row=i, column=1, pady=5, padx=10, sticky="w")
        tk.Label(main_frame, text="* - обязательные поля", font=("Arial", 9, "italic")).grid(row=6, column=0, columnspan=2, sticky="w", pady=10)
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=20)

        tk.Button(button_frame, text="Сохранить", command=self.save_subscription, bg="lightgreen", width=12).pack(side="left", padx=10)
        tk.Button(button_frame, text="Отмена", command=self.window.destroy, bg="lightcoral", width=12).pack(side="left", padx=10)

    def load_data(self):
        try:
            clients = db.get_all_clients()
            client_names = [f"{c[1]}" for c in clients]
            self.clients = {f"{c[1]}": c[0] for c in clients}
            self.comboboxes['client']['values'] = client_names
            if client_names:
                self.comboboxes['client'].set(client_names[0])
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить клиентов: {e}")
        try:
            types = db.get_all_subscription_types()
            type_names = [f"{t[1]} ({t[2]})" for t in types]
            self.types = {f"{t[1]} ({t[2]})": t[0] for t in types}
            self.comboboxes['type']['values'] = type_names
            if type_names:
                self.comboboxes['type'].set(type_names[0])
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить типы абонементов: {e}")

    def load_subscription_data(self):
        subscription = db.get_subscription_by_id(self.subscription_id)
        if not subscription:
            messagebox.showerror("Ошибка", "Не удалось загрузить данные абонемента")
            self.window.destroy()
            return
        client_name = subscription[2]
        self.comboboxes['client'].set(client_name)
        type_name = subscription[3]
        self.comboboxes['type'].set(type_name)
        self.entries['start_date'].insert(0, subscription[4])
        self.entries['end_date'].insert(0, subscription[5])
        self.is_active_var.set(subscription[6])

    def save_subscription(self):
        if not self.comboboxes['client'].get():
            messagebox.showerror("Ошибка", "Выберите клиента")
            return

        if not self.comboboxes['type'].get():
            messagebox.showerror("Ошибка", "Выберите тип абонемента")
            return

        if not self.entries['start_date'].get().strip():
            messagebox.showerror("Ошибка", "Введите дату начала")
            return

        if not self.entries['end_date'].get().strip():
            messagebox.showerror("Ошибка", "Введите дату окончания")
            return

        client_id = self.clients.get(self.comboboxes['client'].get())
        type_id = self.types.get(self.comboboxes['type'].get())
        start_date = self.entries['start_date'].get().strip()
        end_date = self.entries['end_date'].get().strip()
        is_active = self.is_active_var.get()

        if db.update_subscription(self.subscription_id, client_id, type_id, start_date, end_date, is_active):
            messagebox.showinfo("Успех", "Данные абонемента успешно обновлены")
            self.window.destroy()
            self.callback()
        else:
            messagebox.showerror("Ошибка", "Не удалось обновить данные абонемента")