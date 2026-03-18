import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import os
import pandas as pd
from db import db
from add_client_form import AddClientForm
from edit_client_form import EditClientForm
from add_trainer_form import AddTrainerForm
from edit_trainer_form import EditTrainerForm
from add_class_form import AddClassForm
from edit_class_form import EditClassForm
from add_subscription_form import AddSubscriptionForm
from edit_subscription_form import EditSubscriptionForm
from theme import GREEN_THEME, FONTS, apply_theme_to_window, create_styled_button, create_styled_label
from utils import show_error, show_success, show_warning

try:
    import openpyxl
    EXCEL_SUPPORT = True
except ImportError:
    EXCEL_SUPPORT = False

class AdminPanel:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Панель администратора — Фитнес-центр")
        self.root.geometry("1200x700")
        apply_theme_to_window(self.root)
        self.clients_data = []
        self.trainers_data = []
        self.classes_data = []
        self.subscriptions_data = []
        self.search_timers = {}

        self.create_widgets()
        self.load_clients()
        self.load_trainers()
        self.load_classes()
        self.load_subscriptions()

    def create_widgets(self):
        title_label = create_styled_label(self.root, "Управление клиентами, тренерами, занятиями и абонементами", 'heading')
        title_label.pack(pady=10)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        self.clients_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.clients_frame, text="Клиенты")
        self.trainers_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.trainers_frame, text="Тренеры")
        self.classes_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.classes_frame, text="Групповые занятия")
        self.subscriptions_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.subscriptions_frame, text="Абонементы")
        self.create_clients_widgets()
        self.create_trainers_widgets()
        self.create_classes_widgets()
        self.create_subscriptions_widgets()
        self.status_label = tk.Label(self.root, text="Готово", relief="sunken", anchor="w", bg=GREEN_THEME['bg_secondary'], fg=GREEN_THEME['text_primary'], font=FONTS['body'])
        self.status_label.pack(fill="x", side="bottom", padx=10, pady=5)

    def create_search_and_filter_panel(self, parent_frame, filter_config, apply_callback):
        search_filter_frame = tk.Frame(parent_frame)
        search_filter_frame.pack(fill="x", padx=10, pady=5)
        search_frame = tk.Frame(search_filter_frame)
        search_frame.pack(fill="x", pady=5)
        search_label = create_styled_label(search_frame, "Поиск:", 'body')
        search_label.pack(side=tk.LEFT, padx=5)
        search_entry = tk.Entry(search_frame, width=30, font=FONTS['body'], relief='solid', bd=1)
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
        
        reset_btn = create_styled_button(search_frame, "Сброс", reset_search, 'danger', width=10)
        reset_btn.pack(side=tk.LEFT, padx=5)
        filter_frame = tk.Frame(search_filter_frame)
        filter_frame.pack(fill="x", pady=5)
        filter_label = create_styled_label(filter_frame, "Фильтры:", 'body')
        filter_label.pack(side=tk.LEFT, padx=5)
        filter_widgets = {}
        for filter_name, filter_options in filter_config.items():
            filter_name_label = create_styled_label(filter_frame, f"{filter_name}:", 'body')
            filter_name_label.pack(side=tk.LEFT, padx=5)
            combo = ttk.Combobox(filter_frame, values=["Все"] + filter_options, state="readonly", width=15)
            combo.set("Все")
            combo.pack(side=tk.LEFT, padx=5)
            combo.bind("<<ComboboxSelected>>", lambda e, cb=combo: apply_callback())
            filter_widgets[filter_name] = combo

        def reset_filters():
            for combo in filter_widgets.values():
                combo.set("Все")
            apply_callback()

        reset_filters_btn = create_styled_button(filter_frame, "Сброс фильтров", reset_filters, 'warning', width=15)
        reset_filters_btn.pack(side=tk.LEFT, padx=5)
        return search_entry, filter_widgets

    def create_clients_widgets(self):
        button_frame = tk.Frame(self.clients_frame, bg=GREEN_THEME['bg_primary'])
        button_frame.pack(pady=10)
        create_styled_button(
            button_frame,
            "Добавить клиента",
            self.add_client,
            'success',
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Изменить",
            self.edit_client,
            'info',
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Обновить",
            self.load_clients,
            'warning',
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Экспорт в Excel",
            self.export_to_excel,
            'secondary',
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Удалить",
            self.delete_client,
            'danger',
            width=10
        ).pack(side=tk.LEFT, padx=5)

        filter_config = {}
        self.clients_search_entry, self.clients_filters = self.create_search_and_filter_panel(self.clients_frame, filter_config, self.apply_clients_filters)
        table_frame = tk.Frame(self.clients_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        columns = ("ID", "ФИО", "Телефон", "Email", "Дата регистрации")
        self.clients_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        widths = [50, 250, 120, 180, 120]
        for col, width in zip(columns, widths):
            self.clients_tree.heading(col, text=col)
            self.clients_tree.column(col, width=width)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.clients_tree.yview)
        self.clients_tree.configure(yscrollcommand=scrollbar.set)
        self.clients_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_trainers_widgets(self):
        button_frame = tk.Frame(self.trainers_frame, bg=GREEN_THEME['bg_primary'])
        button_frame.pack(pady=10)
        create_styled_button(
            button_frame,
            "Добавить тренера",
            self.add_trainer,
            'success',
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Изменить",
            self.edit_trainer,
            'info',
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Обновить",
            self.load_trainers,
            'warning',
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Удалить",
            self.delete_trainer,
            'danger',
            width=10
        ).pack(side=tk.LEFT, padx=5)

        filter_config = {
            "Специализация": []
        }
        self.trainers_search_entry, self.trainers_filters = self.create_search_and_filter_panel(
            self.trainers_frame, filter_config, self.apply_trainers_filters
        )

        table_frame = tk.Frame(self.trainers_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("ID", "ФИО", "Телефон", "Email", "Дата приёма", "Сертификат", "Рейтинг", "Специализация")
        self.trainers_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)

        widths = [50, 200, 110, 160, 100, 110, 70, 200]
        for col, width in zip(columns, widths):
            self.trainers_tree.heading(col, text=col)
            self.trainers_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.trainers_tree.yview)
        self.trainers_tree.configure(yscrollcommand=scrollbar.set)

        self.trainers_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_classes_widgets(self):
        button_frame = tk.Frame(self.classes_frame, bg=GREEN_THEME['bg_primary'])
        button_frame.pack(pady=10)
        create_styled_button(
            button_frame,
            "Добавить занятие",
            self.add_class,
            'success',
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Изменить",
            self.edit_class,
            'info',
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Обновить",
            self.load_classes,
            'warning',
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Удалить",
            self.delete_class,
            'danger',
            width=10
        ).pack(side=tk.LEFT, padx=5)

        filter_config = {
            "Тренер": [],
            "День недели": [],
            "Уровень": []
        }
        self.classes_search_entry, self.classes_filters = self.create_search_and_filter_panel(
            self.classes_frame, filter_config, self.apply_classes_filters
        )

        table_frame = tk.Frame(self.classes_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("ID", "Название", "Тренер", "День недели", "Время", "Мест всего", "Уровень")
        self.classes_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)

        widths = [50, 180, 150, 100, 100, 80, 90]
        for col, width in zip(columns, widths):
            self.classes_tree.heading(col, text=col)
            self.classes_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.classes_tree.yview)
        self.classes_tree.configure(yscrollcommand=scrollbar.set)

        self.classes_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_subscriptions_widgets(self):
        button_frame = tk.Frame(self.subscriptions_frame, bg=GREEN_THEME['bg_primary'])
        button_frame.pack(pady=10)
        create_styled_button(
            button_frame,
            "Добавить абонемент",
            self.add_subscription,
            'success',
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Изменить",
            self.edit_subscription,
            'info',
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Обновить",
            self.load_subscriptions,
            'warning',
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        create_styled_button(
            button_frame,
            "Удалить",
            self.delete_subscription,
            'danger',
            width=10
        ).pack(side=tk.LEFT, padx=5)

        filter_config = {
            "Клиент": [],
            "Тип": [],
            "Статус": ["Активен", "Истек"]
        }
        self.subscriptions_search_entry, self.subscriptions_filters = self.create_search_and_filter_panel(
            self.subscriptions_frame, filter_config, self.apply_subscriptions_filters
        )

        table_frame = tk.Frame(self.subscriptions_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("ID", "Клиент", "Тип", "Начало", "Окончание", "Статус")
        self.subscriptions_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)

        widths = [50, 180, 150, 100, 100, 90]
        for col, width in zip(columns, widths):
            self.subscriptions_tree.heading(col, text=col)
            self.subscriptions_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.subscriptions_tree.yview)
        self.subscriptions_tree.configure(yscrollcommand=scrollbar.set)

        self.subscriptions_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def filter_data(self, data, search_text, search_columns, filters=None):
        filtered = data
        if search_text:
            search_lower = search_text.lower()
            filtered = [
                row for row in filtered
                if any(str(row[i]).lower().find(search_lower) != -1 for i in search_columns if i < len(row))
            ]
        if filters:
            for filter_name, filter_value in filters.items():
                if filter_value and filter_value != "Все":
                    if filter_name == "Тренер":
                        col_idx = 2
                    elif filter_name == "День недели":
                        col_idx = 3
                    elif filter_name == "Уровень":
                        col_idx = 6
                    elif filter_name == "Клиент":
                        col_idx = 1
                    elif filter_name == "Тип":
                        col_idx = 2
                    elif filter_name == "Статус":
                        col_idx = 5
                    elif filter_name == "Специализация":
                        col_idx = 7
                    else:
                        continue

                    filtered = [
                        row for row in filtered
                        if col_idx < len(row) and str(row[col_idx]) == filter_value
                    ]

        return filtered

    def apply_clients_filters(self):
        search_text = self.clients_search_entry.get().strip()
        filtered = self.filter_data(self.clients_data, search_text, [1, 2, 3])
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)
        for client in filtered:
            formatted_client = [str(field) if field is not None else "" for field in client]
            self.clients_tree.insert("", tk.END, values=formatted_client)

        self.status_label.config(text=f"Найдено клиентов: {len(filtered)} из {len(self.clients_data)}")

    def apply_trainers_filters(self):
        search_text = self.trainers_search_entry.get().strip()
        filters = {}
        if "Специализация" in self.trainers_filters:
            spec = self.trainers_filters["Специализация"].get()
            if spec != "Все":
                filters["Специализация"] = spec
        filtered = self.filter_data(self.trainers_data, search_text, [1, 2, 3, 7])
        if "Специализация" in filters:
            filtered = [row for row in filtered if len(row) > 7 and str(row[7]) == filters["Специализация"]]
        for item in self.trainers_tree.get_children():
            self.trainers_tree.delete(item)
        for trainer in filtered:
            formatted_trainer = [str(field) if field is not None else "" for field in trainer]
            self.trainers_tree.insert("", tk.END, values=formatted_trainer)

        self.status_label.config(text=f"Найдено тренеров: {len(filtered)} из {len(self.trainers_data)}")

    def apply_classes_filters(self):
        search_text = self.classes_search_entry.get().strip()
        filters = {}
        for filter_name in ["Тренер", "День недели", "Уровень"]:
            if filter_name in self.classes_filters:
                value = self.classes_filters[filter_name].get()
                if value != "Все":
                    filters[filter_name] = value
        filtered = self.filter_data(self.classes_data, search_text, [1, 2, 3, 6])
        if "Тренер" in filters:
            filtered = [row for row in filtered if len(row) > 2 and str(row[2]) == filters["Тренер"]]
        if "День недели" in filters:
            filtered = [row for row in filtered if len(row) > 3 and str(row[3]) == filters["День недели"]]
        if "Уровень" in filters:
            filtered = [row for row in filtered if len(row) > 6 and str(row[6]) == filters["Уровень"]]
        for item in self.classes_tree.get_children():
            self.classes_tree.delete(item)
        for cls in filtered:
            formatted_cls = [str(field) if field is not None else "" for field in cls]
            self.classes_tree.insert("", tk.END, values=formatted_cls)

        self.status_label.config(text=f"Найдено занятий: {len(filtered)} из {len(self.classes_data)}")

    def apply_subscriptions_filters(self):
        search_text = self.subscriptions_search_entry.get().strip()
        filters = {}
        for filter_name in ["Клиент", "Тип", "Статус"]:
            if filter_name in self.subscriptions_filters:
                value = self.subscriptions_filters[filter_name].get()
                if value != "Все":
                    filters[filter_name] = value
        filtered = self.filter_data(self.subscriptions_data, search_text, [1, 2])
        if "Клиент" in filters:
            filtered = [row for row in filtered if len(row) > 1 and str(row[1]) == filters["Клиент"]]
        if "Тип" in filters:
            filtered = [row for row in filtered if len(row) > 2 and str(row[2]) == filters["Тип"]]
        if "Статус" in filters:
            status_text = filters["Статус"]
            filtered = [row for row in filtered if len(row) > 5 and str(row[5]) == status_text]
        for item in self.subscriptions_tree.get_children():
            self.subscriptions_tree.delete(item)
        for sub in filtered:
            formatted_sub = [str(field) if field is not None else "" for field in sub]
            self.subscriptions_tree.insert("", tk.END, values=formatted_sub)

        self.status_label.config(text=f"Найдено абонементов: {len(filtered)} из {len(self.subscriptions_data)}")

    def load_clients(self):
        self.status_label.config(text="Загрузка данных...")
        self.root.update()
        self.clients_data = db.get_all_clients()
        if not self.clients_data:
            self.status_label.config(text="Нет данных о клиентах")
            return
        self.apply_clients_filters()

    def load_trainers(self):
        self.status_label.config(text="Загрузка данных...")
        self.root.update()
        self.trainers_data = db.get_all_trainers()
        if not self.trainers_data:
            self.status_label.config(text="Нет данных о тренерах")
            return
        specializations = list(set([str(row[7]) for row in self.trainers_data if len(row) > 7 and row[7]]))
        specializations.sort()
        if "Специализация" in self.trainers_filters:
            self.trainers_filters["Специализация"]["values"] = ["Все"] + specializations
        self.apply_trainers_filters()

    def load_classes(self):
        self.status_label.config(text="Загрузка данных...")
        self.root.update()
        self.classes_data = db.get_all_classes()
        if not self.classes_data:
            self.status_label.config(text="Нет данных о занятиях")
            return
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

    def load_subscriptions(self):
        self.status_label.config(text="Загрузка данных...")
        self.root.update()
        raw_data = db.get_all_subscriptions()
        if not raw_data:
            self.status_label.config(text="Нет данных об абонементах")
            self.subscriptions_data = []
            return
        self.subscriptions_data = []
        for sub in raw_data:
            formatted_sub = list(sub)
            if len(formatted_sub) > 5:
                is_active = formatted_sub[5]
                formatted_sub[5] = "Активен" if is_active else "Истек"
            self.subscriptions_data.append(formatted_sub)
        clients = list(set([str(row[1]) for row in self.subscriptions_data if len(row) > 1 and row[1]]))
        clients.sort()
        if "Клиент" in self.subscriptions_filters:
            self.subscriptions_filters["Клиент"]["values"] = ["Все"] + clients
        types = db.get_all_subscription_types()
        if "Тип" in self.subscriptions_filters:
            self.subscriptions_filters["Тип"]["values"] = ["Все"] + types
        self.apply_subscriptions_filters()

    def add_client(self):
        AddClientForm(self.root, self.load_clients)

    def edit_client(self):
        selected_item = self.clients_tree.selection()
        if not selected_item:
            show_warning("Выберите клиента для редактирования")
            return

        try:
            client_id = int(self.clients_tree.item(selected_item[0])['values'][0])
            EditClientForm(self.root, self.load_clients, client_id)
        except (ValueError, IndexError) as e:
            show_error(f"Ошибка при выборе клиента: {e}")

    def add_trainer(self):
        AddTrainerForm(self.root, self.load_trainers)

    def edit_trainer(self):
        selected_item = self.trainers_tree.selection()
        if not selected_item:
            show_warning("Выберите тренера для редактирования")
            return

        try:
            trainer_id = int(self.trainers_tree.item(selected_item[0])['values'][0])
            EditTrainerForm(self.root, self.load_trainers, trainer_id)
        except (ValueError, IndexError) as e:
            show_error(f"Ошибка при выборе тренера: {e}")

    def add_class(self):
        AddClassForm(self.root, self.load_classes)

    def edit_class(self):
        selected_item = self.classes_tree.selection()
        if not selected_item:
            show_warning("Выберите занятие для редактирования")
            return

        try:
            class_id = int(self.classes_tree.item(selected_item[0])['values'][0])
            EditClassForm(self.root, self.load_classes, class_id)
        except (ValueError, IndexError) as e:
            show_error(f"Ошибка при выборе занятия: {e}")

    def add_subscription(self):
        AddSubscriptionForm(self.root, self.load_subscriptions)

    def edit_subscription(self):
        selected_item = self.subscriptions_tree.selection()
        if not selected_item:
            show_warning("Выберите абонемент для редактирования")
            return

        try:
            subscription_id = int(self.subscriptions_tree.item(selected_item[0])['values'][0])
            EditSubscriptionForm(self.root, self.load_subscriptions, subscription_id)
        except (ValueError, IndexError) as e:
            show_error(f"Ошибка при выборе абонемента: {e}")

    def delete_client(self):
        selected_item = self.clients_tree.selection()
        if not selected_item:
            show_warning("Выберите клиента для удаления")
            return

        try:
            client_id = int(self.clients_tree.item(selected_item[0])['values'][0])
            client_name = self.clients_tree.item(selected_item[0])['values'][1]
            
            if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить клиента '{client_name}'?"):
                if db.delete_client(client_id):
                    show_success("Клиент успешно удалён")
                    self.load_clients()
                else:
                    show_error("Не удалось удалить клиента")
        except (ValueError, IndexError) as e:
            show_error(f"Ошибка при удалении клиента: {e}")

    def delete_trainer(self):
        selected_item = self.trainers_tree.selection()
        if not selected_item:
            show_warning("Выберите тренера для удаления")
            return

        try:
            trainer_id = int(self.trainers_tree.item(selected_item[0])['values'][0])
            trainer_name = self.trainers_tree.item(selected_item[0])['values'][1]
            
            if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить тренера '{trainer_name}'?"):
                if db.delete_trainer(trainer_id):
                    show_success("Тренер успешно удалён")
                    self.load_trainers()
                else:
                    show_error("Не удалось удалить тренера")
        except (ValueError, IndexError) as e:
            show_error(f"Ошибка при удалении тренера: {e}")

    def delete_class(self):
        selected_item = self.classes_tree.selection()
        if not selected_item:
            show_warning("Выберите занятие для удаления")
            return

        try:
            class_id = int(self.classes_tree.item(selected_item[0])['values'][0])
            class_name = self.classes_tree.item(selected_item[0])['values'][1]
            
            if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить занятие '{class_name}'?"):
                if db.delete_class(class_id):
                    show_success("Занятие успешно удалено")
                    self.load_classes()
                else:
                    show_error("Не удалось удалить занятие")
        except (ValueError, IndexError) as e:
            show_error(f"Ошибка при удалении занятия: {e}")

    def delete_subscription(self):
        selected_item = self.subscriptions_tree.selection()
        if not selected_item:
            show_warning("Выберите абонемент для удаления")
            return

        try:
            subscription_id = int(self.subscriptions_tree.item(selected_item[0])['values'][0])
            
            if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить абонемент?"):
                if db.delete_subscription(subscription_id):
                    show_success("Абонемент успешно удалён")
                    self.load_subscriptions()
                else:
                    show_error("Не удалось удалить абонемент")
        except (ValueError, IndexError) as e:
            show_error(f"Ошибка при удалении абонемента: {e}")

    def excel_not_available(self):
        messagebox.showerror(
            "Ошибка",
            "Библиотека openpyxl не установлена.\n"
            "Установите её командой: pip install openpyxl"
        )

    def export_to_excel(self):
        if not EXCEL_SUPPORT:
            self.excel_not_available()
            return

        try:
            clients_data = []
            for item in self.clients_tree.get_children():
                values = self.clients_tree.item(item)['values']
                clients_data.append(values[1:])
            if not clients_data:
                messagebox.showwarning("Предупреждение", "Нет данных для экспорта")
                return
            columns = ["ФИО", "Телефон", "Email", "Дата регистрации"]
            df = pd.DataFrame(clients_data, columns=columns)
            def normalize_for_sort(text):
                if pd.isna(text):
                    return ''
                text = str(text).lower()
                text = text.replace('ё', 'е')
                return text
            df = df.sort_values('ФИО', ascending=True, key=lambda x: x.apply(normalize_for_sort), na_position='last')
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Сохранить отчет как"
            )
            if not file_path:
                return
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Клиенты', index=False, startrow=4)
                worksheet = writer.sheets['Клиенты']
                self.add_report_header_simple(worksheet, len(clients_data))
                self.adjust_column_widths(worksheet)
                stats_data = self.generate_statistics(df)
                stats_data.to_excel(writer, sheet_name='Статистика', index=False, startrow=4)

                worksheet_stats = writer.sheets['Статистика']
                self.add_report_header_simple(worksheet_stats, len(clients_data))
                self.adjust_column_widths(worksheet_stats)

            messagebox.showinfo("Успех", f"Отчет успешно сохранен:\n{file_path}")
            self.status_label.config(text=f"Экспортировано {len(clients_data)} записей в Excel")

            if messagebox.askyesno("Открыть файл", "Хотите открыть полученный файл?"):
                try:
                    os.startfile(file_path)
                except:
                    messagebox.showinfo("Информация", f"Файл сохранен: {file_path}")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте в Excel:\n{str(e)}")
            self.status_label.config(text="Ошибка экспорта")

    def add_report_header_simple(self, worksheet, client_count):
        worksheet['A1'] = "ОТЧЕТ ПО КЛИЕНТАМ"
        worksheet['A2'] = f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        worksheet['A3'] = f"Количество записей: {client_count}"
        worksheet['A4'] = " "

    def generate_statistics(self, df):
        stats = []
        df_stats = df.copy()
        stats.append(["ОБЩАЯ СТАТИСТИКА", ""])
        stats.append(["Всего клиентов", len(df_stats)])
        stats.append(["Дата формирования отчета", datetime.now().strftime('%d.%m.%Y %H:%M')])
        stats.append(["", ""])
        if 'Дата регистрации' in df_stats.columns:
            stats.append(["СТАТИСТИКА ПО ДАТАМ РЕГИСТРАЦИИ", ""])
            try:
                df_stats['Месяц'] = pd.to_datetime(df_stats['Дата регистрации'], format='%d.%m.%Y', errors='coerce').dt.to_period('M')
                month_stats = df_stats['Месяц'].value_counts().sort_index()
                for month, count in month_stats.items():
                    if pd.notna(month):
                        stats.append([str(month), count])
            except:
                stats.append(["Не удалось обработать даты", ""])
            stats.append(["", ""])
        if 'Email' in df_stats.columns:
            stats.append(["СТАТИСТИКА ПО ДОМЕНАМ EMAIL (Топ-5)", ""])
            try:
                df_stats['Домен'] = df_stats['Email'].str.split('@').str[1]
                domain_stats = df_stats['Домен'].value_counts().head(5)
                for domain, count in domain_stats.items():
                    if pd.notna(domain):
                        stats.append([domain, count])
            except:
                stats.append(["Не удалось обработать email", ""])
            stats.append(["", ""])
        if 'ФИО' in df_stats.columns:
            stats.append(["СТАТИСТИКА ПО ПЕРВЫМ БУКВАМ ФИО", ""])
            try:
                df_stats['Первая буква'] = df_stats['ФИО'].str[0].str.upper()
                letter_stats = df_stats['Первая буква'].value_counts().sort_index()
                for letter, count in letter_stats.items():
                    if pd.notna(letter) and letter.isalpha():
                        stats.append([f"На букву '{letter}'", count])
            except:
                stats.append(["Не удалось обработать ФИО", ""])

        return pd.DataFrame(stats, columns=["Параметр", "Значение"])

    def adjust_column_widths(self, worksheet):
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if cell.value:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width

    def export_current_filtered_data(self):
        return self.export_to_excel()

    def run(self):
        self.root.mainloop()
