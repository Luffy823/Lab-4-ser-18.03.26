import tkinter as tk
from tkinter import ttk, messagebox
from db import db

class ClientPanel:
    def __init__(self, client_id):
        self.client_id = client_id
        self.root = tk.Tk()
        self.root.title("Панель клиента — Фитнес-центр")
        self.root.geometry("1200x700")
        self.classes_data = []
        self.visits_data = []
        self.search_timers = {}

        self.create_widgets()
        self.load_subscription()
        self.load_available_classes()
        self.load_my_visits()

    def create_widgets(self):
        tk.Label(self.root, text=f"Панель клиента", font=("Arial", 14, "bold")).pack(pady=10)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        self.subscription_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.subscription_frame, text="Мой абонемент")
        self.classes_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.classes_frame, text="Доступные занятия")
        self.visits_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.visits_frame, text="Мои посещения")
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=10)
        tk.Button(control_frame, text="Обновить", command=self.refresh_data, bg="lightblue").pack(side="left", padx=5)
        tk.Button(control_frame, text="Выход", command=self.on_exit, bg="lightcoral").pack(side="right", padx=5)
        self.status_label = tk.Label(self.root, text="Готово", relief="sunken", anchor="w")
        self.status_label.pack(fill="x", side="bottom", padx=10, pady=5)

    def create_search_and_filter_panel(self, parent_frame, filter_config, apply_callback):
        search_filter_frame = tk.Frame(parent_frame)
        search_filter_frame.pack(fill="x", padx=10, pady=5)
        search_frame = tk.Frame(search_filter_frame)
        search_frame.pack(fill="x", pady=5)

        tk.Label(search_frame, text="Поиск:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        search_entry = tk.Entry(search_frame, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        def on_search_change(event=None):
            timer_key = f"{parent_frame}_{id(search_entry)}"
            if timer_key in self.search_timers:
                self.root.after_cancel(self.search_timers[timer_key])
            self.search_timers[timer_key] = self.root.after(300, apply_callback)
        
        search_entry.bind("<KeyRelease>", on_search_change)
        
        def reset_search():
            search_entry.delete(0, tk.END)
            apply_callback()
        
        tk.Button(search_frame, text="Сброс", command=reset_search, bg="lightcoral", width=10).pack(side=tk.LEFT, padx=5)
        filter_frame = tk.Frame(search_filter_frame)
        filter_frame.pack(fill="x", pady=5)

        tk.Label(filter_frame, text="Фильтры:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        filter_widgets = {}
        for filter_name, filter_options in filter_config.items():
            tk.Label(filter_frame, text=f"{filter_name}:").pack(side=tk.LEFT, padx=5)
            combo = ttk.Combobox(filter_frame, values=["Все"] + filter_options, state="readonly", width=15)
            combo.set("Все")
            combo.pack(side=tk.LEFT, padx=5)
            combo.bind("<<ComboboxSelected>>", lambda e, cb=combo: apply_callback())
            filter_widgets[filter_name] = combo

        def reset_filters():
            for combo in filter_widgets.values():
                combo.set("Все")
            apply_callback()

        tk.Button(filter_frame, text="Сброс фильтров", command=reset_filters, bg="lightyellow", width=15).pack(side=tk.LEFT, padx=5)

        return search_entry, filter_widgets

    def load_subscription(self):
        for widget in self.subscription_frame.winfo_children():
            widget.destroy()

        tk.Label(self.subscription_frame, text="Информация об абонементе", font=("Arial", 12, "bold")).pack(pady=5)

        try:
            cursor = db.connection.cursor()
            query = """
            SELECT st.type_name, s.start_date, s.end_date, s.is_active
            FROM Subscriptions s
            JOIN SubscriptionTypes st ON s.type_id = st.type_id
            WHERE s.client_id = ?
            ORDER BY s.start_date DESC
            """
            cursor.execute(query, (self.client_id,))
            subs = cursor.fetchall()
            cursor.close()

            if subs:
                current_sub = subs[0]  # Берем самый новый абонемент
                status = "Активен" if current_sub[3] else "Истек"
                info_text = f"""
Тип абонемента: {current_sub[0]}
Начало: {current_sub[1]}
Окончание: {current_sub[2]}
Статус: {status}
                """
                tk.Label(self.subscription_frame, text=info_text, justify="left").pack(pady=10)
            else:
                tk.Label(self.subscription_frame, text="У вас нет активного абонемента.", fg="red").pack(pady=10)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить абонемент: {e}")

    def load_available_classes(self):
        for widget in self.classes_frame.winfo_children():
            widget.destroy()
        tk.Label(self.classes_frame, text="Доступные занятия", font=("Arial", 12, "bold")).pack(pady=5)
        button_frame = tk.Frame(self.classes_frame)
        button_frame.pack(pady=5)
        tk.Button(button_frame, text="Обновить", command=self.load_available_classes, bg="lightyellow", width=12).pack(side=tk.LEFT, padx=5)
        filter_config = {
            "Тренер": [],
            "День недели": [],
            "Уровень": []
        }
        self.classes_search_entry, self.classes_filters = self.create_search_and_filter_panel(
            self.classes_frame, filter_config, self.apply_classes_filters
        )

        try:
            cursor = db.connection.cursor()
            query = """
            SELECT gc.class_id, gc.name, t.full_name, gc.day_of_week, gc.start_time, gc.end_time,
                   gc.max_participants - ISNULL(COUNT(r.registration_id), 0) as free_spots, gc.difficulty_level
            FROM GroupClasses gc
            JOIN Trainers t ON gc.trainer_id = t.trainer_id
            LEFT JOIN Registrations r ON gc.class_id = r.class_id AND r.is_active = 1
            GROUP BY gc.class_id, gc.name, t.full_name, gc.day_of_week, gc.start_time, gc.end_time, gc.max_participants, gc.difficulty_level
            HAVING gc.max_participants - ISNULL(COUNT(r.registration_id), 0) > 0
            ORDER BY gc.day_of_week, gc.start_time
            """
            cursor.execute(query)
            raw_data = cursor.fetchall()
            cursor.close()
            self.classes_data = [list(row) for row in raw_data]
            trainers = list(set([str(row[2]) for row in self.classes_data if len(row) > 2 and row[2]]))
            trainers.sort()
            if "Тренер" in self.classes_filters:
                self.classes_filters["Тренер"]["values"] = ["Все"] + trainers

            days = db.get_all_days_of_week()
            if "День недели" in self.classes_filters:
                self.classes_filters["День недели"]["values"] = ["Все"] + days

            levels = db.get_all_difficulty_levels()
            if "Уровень" in self.classes_filters:
                self.classes_filters["Уровень"]["values"] = ["Все"] + levels
            self.apply_classes_filters()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить занятия: {e}")

    def apply_classes_filters(self):
        search_text = self.classes_search_entry.get().strip()
        filters = {}
        for filter_name in ["Тренер", "День недели", "Уровень"]:
            if filter_name in self.classes_filters:
                value = self.classes_filters[filter_name].get()
                if value != "Все":
                    filters[filter_name] = value
        filtered = self.classes_data.copy()
        if search_text:
            search_lower = search_text.lower()
            filtered = [
                row for row in filtered
                if any(str(row[i]).lower().find(search_lower) != -1 for i in [1, 2, 3] if i < len(row))
            ]

        # Применяем фильтры
        if "Тренер" in filters:
            filtered = [row for row in filtered if len(row) > 2 and str(row[2]) == filters["Тренер"]]
        if "День недели" in filters:
            filtered = [row for row in filtered if len(row) > 3 and str(row[3]) == filters["День недели"]]
        if "Уровень" in filters:
            filtered = [row for row in filtered if len(row) > 6 and str(row[6]) == filters["Уровень"]]
        table_frame = tk.Frame(self.classes_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("ID", "Название", "Тренер", "День", "Время", "Свободно")
        class_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        widths = [50, 180, 150, 100, 80, 80]
        for col, w in zip(columns, widths):
            class_tree.heading(col, text=col)
            class_tree.column(col, width=w)

        for cls in filtered:
            formatted_cls = [str(field) if field is not None else "" for field in cls]
            class_tree.insert("", tk.END, values=formatted_cls)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=class_tree.yview)
        class_tree.configure(yscrollcommand=scrollbar.set)

        class_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def register():
            sel = class_tree.selection()
            if not sel:
                messagebox.showwarning("Внимание", "Выберите занятие")
                return
            class_id = class_tree.item(sel[0])['values'][0]
            if db.add_registration(self.client_id, class_id):
                messagebox.showinfo("Успех", f"Вы записаны на занятие ID {class_id}!")
                self.refresh_data()
            else:
                messagebox.showerror("Ошибка", "Не удалось записаться на занятие")

        tk.Button(table_frame, text="Записаться", command=register, bg="lightgreen").pack(pady=10)

        self.status_label.config(text=f"Найдено занятий: {len(filtered)} из {len(self.classes_data)}")

    def load_my_visits(self):
        for widget in self.visits_frame.winfo_children():
            widget.destroy()
        tk.Label(self.visits_frame, text="История моих посещений", font=("Arial", 12, "bold")).pack(pady=5)
        button_frame = tk.Frame(self.visits_frame)
        button_frame.pack(pady=5)
        tk.Button(button_frame, text="Обновить", command=self.load_my_visits, bg="lightyellow", width=12).pack(side=tk.LEFT, padx=5)
        filter_config = {
            "Тренер": [],
            "Статус": ["Посетил", "Пропустил"]
        }
        self.visits_search_entry, self.visits_filters = self.create_search_and_filter_panel(
            self.visits_frame, filter_config, self.apply_visits_filters
        )

        try:
            cursor = db.connection.cursor()
            query = """
            SELECT gc.name, t.full_name, CONVERT(VARCHAR, v.visit_date, 104), v.status, v.notes
            FROM Visits v
            JOIN GroupClasses gc ON v.class_id = gc.class_id
            JOIN Trainers t ON gc.trainer_id = t.trainer_id
            WHERE v.client_id = ?
            ORDER BY v.visit_date DESC
            """
            cursor.execute(query, (self.client_id,))
            raw_data = cursor.fetchall()
            cursor.close()
            self.visits_data = [list(row) for row in raw_data]
            trainers = list(set([str(row[1]) for row in self.visits_data if len(row) > 1 and row[1]]))
            trainers.sort()
            if "Тренер" in self.visits_filters:
                self.visits_filters["Тренер"]["values"] = ["Все"] + trainers
            self.apply_visits_filters()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить посещения: {e}")

    def apply_visits_filters(self):
        search_text = self.visits_search_entry.get().strip()
        filters = {}
        for filter_name in ["Тренер", "Статус"]:
            if filter_name in self.visits_filters:
                value = self.visits_filters[filter_name].get()
                if value != "Все":
                    filters[filter_name] = value
        filtered = self.visits_data.copy()
        if search_text:
            search_lower = search_text.lower()
            filtered = [
                row for row in filtered
                if any(str(row[i]).lower().find(search_lower) != -1 for i in [0, 1, 2, 4] if i < len(row))
            ]

        # Применяем фильтры
        if "Тренер" in filters:
            filtered = [row for row in filtered if len(row) > 1 and str(row[1]) == filters["Тренер"]]
        if "Статус" in filters:
            filtered = [row for row in filtered if len(row) > 3 and str(row[3]) == filters["Статус"]]
        table_frame = tk.Frame(self.visits_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("Занятие", "Тренер", "Дата", "Статус", "Комментарий")
        visits_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        widths = [180, 150, 100, 100, 150]
        for col, w in zip(columns, widths):
            visits_tree.heading(col, text=col)
            visits_tree.column(col, width=w)

        for v in filtered:
            formatted_v = [str(field) if field is not None else "" for field in v]
            visits_tree.insert("", tk.END, values=formatted_v)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=visits_tree.yview)
        visits_tree.configure(yscrollcommand=scrollbar.set)

        visits_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.status_label.config(text=f"Найдено посещений: {len(filtered)} из {len(self.visits_data)}")

    def refresh_data(self):
        self.load_subscription()
        self.load_available_classes()
        self.load_my_visits()

    def on_exit(self):
        if messagebox.askyesno("Подтверждение", "Вы действительно хотите выйти?"):
            self.root.destroy()

    def run(self):
        self.root.mainloop()
