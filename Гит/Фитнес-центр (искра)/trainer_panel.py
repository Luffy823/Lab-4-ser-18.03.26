import tkinter as tk
from tkinter import ttk, messagebox
from db import db

class TrainerPanel:
    def __init__(self, trainer_id):
        self.trainer_id = trainer_id
        self.root = tk.Tk()
        self.root.title("Панель тренера — Фитнес-центр")
        self.root.geometry("1200x700")
        self.schedule_data = []
        self.participants_data = []
        self.search_timers = {}

        self.create_widgets()

    def create_widgets(self):
        tk.Label(self.root, text=f"Панель тренера", font=("Arial", 14, "bold")).pack(pady=10)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        self.schedule_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.schedule_frame, text="Моё расписание")
        self.participants_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.participants_frame, text="Участники")
        self.attendance_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.attendance_frame, text="Отметка посещаемости")
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=10)
        tk.Button(control_frame, text="Обновить", command=self.refresh_data, bg="lightblue").pack(side="left", padx=5)
        tk.Button(control_frame, text="Выход", command=self.on_exit, bg="lightcoral").pack(side="right", padx=5)
        self.status_label = tk.Label(self.root, text="Готово", relief="sunken", anchor="w")
        self.status_label.pack(fill="x", side="bottom", padx=10, pady=5)
        self.load_schedule()
        self.load_participants()
        self.load_attendance()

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

    def load_schedule(self):
        for widget in self.schedule_frame.winfo_children():
            widget.destroy()
        tk.Label(self.schedule_frame, text="Мои занятия", font=("Arial", 12, "bold")).pack(pady=5)
        button_frame = tk.Frame(self.schedule_frame)
        button_frame.pack(pady=5)
        tk.Button(button_frame, text="Обновить", command=self.load_schedule, bg="lightyellow", width=12).pack(side=tk.LEFT, padx=5)
        filter_config = {
            "День недели": [],
            "Уровень": []
        }
        self.schedule_search_entry, self.schedule_filters = self.create_search_and_filter_panel(
            self.schedule_frame, filter_config, self.apply_schedule_filters
        )

        try:
            raw_data = db.get_classes_by_trainer_id(self.trainer_id)
            self.schedule_data = [list(row) for row in raw_data]
            days = db.get_all_days_of_week()
            if "День недели" in self.schedule_filters:
                self.schedule_filters["День недели"]["values"] = ["Все"] + days

            levels = db.get_all_difficulty_levels()
            if "Уровень" in self.schedule_filters:
                self.schedule_filters["Уровень"]["values"] = ["Все"] + levels
            self.apply_schedule_filters()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить расписание: {e}")

    def apply_schedule_filters(self):
        search_text = self.schedule_search_entry.get().strip()
        filters = {}
        for filter_name in ["День недели", "Уровень"]:
            if filter_name in self.schedule_filters:
                value = self.schedule_filters[filter_name].get()
                if value != "Все":
                    filters[filter_name] = value
        filtered = self.schedule_data.copy()
        if search_text:
            search_lower = search_text.lower()
            filtered = [
                row for row in filtered
                if any(str(row[i]).lower().find(search_lower) != -1 for i in [1, 3, 7] if i < len(row))
            ]
        if "День недели" in filters:
            filtered = [row for row in filtered if len(row) > 3 and str(row[3]) == filters["День недели"]]
        if "Уровень" in filters:
            filtered = [row for row in filtered if len(row) > 7 and str(row[7]) == filters["Уровень"]]
        table_frame = tk.Frame(self.schedule_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("ID", "Название", "День недели", "Время", "Мест всего", "Уровень")
        class_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        widths = [50, 180, 100, 100, 80, 90]
        for col, w in zip(columns, widths):
            class_tree.heading(col, text=col)
            class_tree.column(col, width=w)

        for cls in filtered:
            formatted_cls = [
                str(cls[0]) if len(cls) > 0 else "",
                str(cls[1]) if len(cls) > 1 else "",
                str(cls[3]) if len(cls) > 3 else "",
                f"{str(cls[4]) if len(cls) > 4 else ''}-{str(cls[5]) if len(cls) > 5 else ''}",
                str(cls[6]) if len(cls) > 6 else "",
                str(cls[7]) if len(cls) > 7 else ""
            ]
            class_tree.insert("", tk.END, values=formatted_cls)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=class_tree.yview)
        class_tree.configure(yscrollcommand=scrollbar.set)

        class_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.status_label.config(text=f"Найдено занятий: {len(filtered)} из {len(self.schedule_data)}")

    def load_participants(self):
        for widget in self.participants_frame.winfo_children():
            widget.destroy()
        tk.Label(self.participants_frame, text="Участники моих занятий", font=("Arial", 12, "bold")).pack(pady=5)
        button_frame = tk.Frame(self.participants_frame)
        button_frame.pack(pady=5)
        tk.Button(button_frame, text="Обновить", command=self.load_participants, bg="lightyellow", width=12).pack(side=tk.LEFT, padx=5)
        filter_config = {
            "Занятие": [],
            "Статус": ["Активна", "Отменена"]
        }
        self.participants_search_entry, self.participants_filters = self.create_search_and_filter_panel(
            self.participants_frame, filter_config, self.apply_participants_filters
        )

        try:
            trainer_classes = db.get_classes_by_trainer_id(self.trainer_id)
            participants_list = []
            for cls in trainer_classes:
                registrations = db.get_registrations_for_class(cls[0])  # class_id
                for reg in registrations:
                    participants_list.append([
                        cls[1],  # Название занятия
                        reg[1],  # ФИО клиента
                        reg[2],  # Дата записи
                        "Активна" if reg[3] else "Отменена"
                    ])

            self.participants_data = participants_list
            classes = list(set([str(row[0]) for row in self.participants_data if len(row) > 0 and row[0]]))
            classes.sort()
            if "Занятие" in self.participants_filters:
                self.participants_filters["Занятие"]["values"] = ["Все"] + classes
            self.apply_participants_filters()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить участников: {e}")

    def apply_participants_filters(self):
        search_text = self.participants_search_entry.get().strip()
        filters = {}
        for filter_name in ["Занятие", "Статус"]:
            if filter_name in self.participants_filters:
                value = self.participants_filters[filter_name].get()
                if value != "Все":
                    filters[filter_name] = value
        filtered = self.participants_data.copy()
        if search_text:
            search_lower = search_text.lower()
            filtered = [
                row for row in filtered
                if any(str(row[i]).lower().find(search_lower) != -1 for i in [0, 1, 2] if i < len(row))
            ]
        if "Занятие" in filters:
            filtered = [row for row in filtered if len(row) > 0 and str(row[0]) == filters["Занятие"]]
        if "Статус" in filters:
            filtered = [row for row in filtered if len(row) > 3 and str(row[3]) == filters["Статус"]]
        table_frame = tk.Frame(self.participants_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("Занятие", "Клиент", "Дата записи", "Статус")
        participants_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        widths = [180, 180, 100, 80]
        for col, w in zip(columns, widths):
            participants_tree.heading(col, text=col)
            participants_tree.column(col, width=w)

        for reg in filtered:
            formatted_reg = [str(field) if field is not None else "" for field in reg]
            participants_tree.insert("", tk.END, values=formatted_reg)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=participants_tree.yview)
        participants_tree.configure(yscrollcommand=scrollbar.set)

        participants_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.status_label.config(text=f"Найдено участников: {len(filtered)} из {len(self.participants_data)}")

    def load_attendance(self):
        for widget in self.attendance_frame.winfo_children():
            widget.destroy()
        tk.Label(self.attendance_frame, text="Отметка посещаемости", font=("Arial", 12, "bold")).pack(pady=5)
        button_frame = tk.Frame(self.attendance_frame)
        button_frame.pack(pady=5)
        tk.Button(button_frame, text="Обновить", command=self.load_attendance, bg="lightyellow", width=12).pack(side=tk.LEFT, padx=5)
        tk.Label(self.attendance_frame, text="Выберите занятие:").pack(pady=5)
        self.class_combobox = ttk.Combobox(self.attendance_frame, state="readonly", width=30)
        self.class_combobox.pack(pady=5)
        self.class_combobox.bind("<<ComboboxSelected>>", lambda e: self.load_students_for_class())
        try:
            trainer_classes = db.get_classes_by_trainer_id(self.trainer_id)
            class_names = [f"{c[1]} ({c[3]} {c[4]}-{c[5]})" for c in trainer_classes]
            self.class_combobox['values'] = class_names
            if class_names:
                self.class_combobox.set(class_names[0])
                self.load_students_for_class()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить занятия: {e}")
        tk.Button(self.attendance_frame, text="Отметить посещаемость", command=self.mark_attendance, bg="lightgreen").pack(pady=10)

    def load_students_for_class(self):
        selected_class = self.class_combobox.get()
        if not selected_class:
            return
        try:
            trainer_classes = db.get_classes_by_trainer_id(self.trainer_id)
            for cls in trainer_classes:
                class_name = f"{cls[1]} ({cls[3]} {cls[4]}-{cls[5]})"
                if class_name == selected_class:
                    class_id = cls[0]
                    break
            else:
                return
            registrations = db.get_registrations_for_class(class_id)
            for widget in self.attendance_frame.winfo_children():
                if isinstance(widget, ttk.Treeview):
                    widget.destroy()
                elif isinstance(widget, ttk.Scrollbar):
                    widget.destroy()
            columns = ("Клиент", "Дата записи", "Статус")
            students_tree = ttk.Treeview(self.attendance_frame, columns=columns, show="headings", height=10)

            widths = [180, 100, 80]
            for col, w in zip(columns, widths):
                students_tree.heading(col, text=col)
                students_tree.column(col, width=w)

            for reg in registrations:
                students_tree.insert("", tk.END, values=(
                    reg[1],  # ФИО клиента
                    reg[2],  # Дата записи
                    "Активна" if reg[3] else "Отменена"
                ))

            scrollbar = ttk.Scrollbar(self.attendance_frame, orient="vertical", command=students_tree.yview)
            students_tree.configure(yscrollcommand=scrollbar.set)

            students_tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
            scrollbar.pack(side="right", fill="y", pady=5)
            self.current_class_id = class_id

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить участников: {e}")

    def mark_attendance(self):
        selected_class = self.class_combobox.get()
        if not selected_class:
            messagebox.showwarning("Внимание", "Выберите занятие")
            return
        try:
            trainer_classes = db.get_classes_by_trainer_id(self.trainer_id)
            for cls in trainer_classes:
                class_name = f"{cls[1]} ({cls[3]} {cls[4]}-{cls[5]})"
                if class_name == selected_class:
                    class_id = cls[0]
                    break
            else:
                return
            registrations = db.get_registrations_for_class(class_id)
            MarkAttendanceForm(self.root, self, class_id, registrations)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось отметить посещаемость: {e}")

    def refresh_data(self):
        self.load_schedule()
        self.load_participants()
        self.load_attendance()

    def on_exit(self):
        if messagebox.askyesno("Подтверждение", "Вы действительно хотите выйти?"):
            self.root.destroy()

    def run(self):
        self.root.mainloop()

class MarkAttendanceForm:
    def __init__(self, parent, callback, class_id, registrations):
        self.window = tk.Toplevel(parent)
        self.window.title("Отметка посещаемости")
        self.window.geometry("500x400")
        self.callback = callback
        self.class_id = class_id
        self.registrations = registrations

        self.create_form()

    def create_form(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        tk.Label(main_frame, text="Отметка посещаемости", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=10)
        columns = ("Клиент", "Дата записи", "Статус")
        self.students_tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=10)

        widths = [180, 100, 80]
        for col, w in zip(columns, widths):
            self.students_tree.heading(col, text=col)
            self.students_tree.column(col, width=w)

        for reg in self.registrations:
            self.students_tree.insert("", tk.END, values=(
                reg[1],
                reg[2],
                "Активна" if reg[3] else "Отменена"
            ))

        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=scrollbar.set)

        self.students_tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y", pady=5)
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=20)

        tk.Button(button_frame, text="Посетил", command=self.mark_present, bg="lightgreen").pack(side="left", padx=10)
        tk.Button(button_frame, text="Пропустил", command=self.mark_absent, bg="lightyellow").pack(side="left", padx=10)
        tk.Button(button_frame, text="Отмена", command=self.window.destroy, bg="lightcoral").pack(side="left", padx=10)

    def mark_present(self):
        selected_item = self.students_tree.selection()
        if not selected_item:
            messagebox.showwarning("Внимание", "Выберите клиента")
            return
        client_name = self.students_tree.item(selected_item[0])['values'][0]
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT client_id FROM Clients WHERE full_name = ?", (client_name,))
            result = cursor.fetchone()
            cursor.close()
            if result:
                client_id = result[0]
                from datetime import datetime
                db.add_visit(client_id, self.class_id, datetime.now(), "Посетил", "Без комментариев")
                messagebox.showinfo("Успех", f"{client_name} отмечен как 'Посетил'")
                self.window.destroy()
                self.callback.refresh_data()
            else:
                messagebox.showerror("Ошибка", "Не удалось найти клиента")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось отметить посещаемость: {e}")

    def mark_absent(self):
        selected_item = self.students_tree.selection()
        if not selected_item:
            messagebox.showwarning("Внимание", "Выберите клиента")
            return
        client_name = self.students_tree.item(selected_item[0])['values'][0]
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT client_id FROM Clients WHERE full_name = ?", (client_name,))
            result = cursor.fetchone()
            cursor.close()
            if result:
                client_id = result[0]
                from datetime import datetime
                db.add_visit(client_id, self.class_id, datetime.now(), "Пропустил", "Без комментариев")
                messagebox.showinfo("Успех", f"{client_name} отмечен как 'Пропустил'")
                self.window.destroy()
                self.callback.refresh_data()
            else:
                messagebox.showerror("Ошибка", "Не удалось найти клиента")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось отметить посещаемость: {e}")
