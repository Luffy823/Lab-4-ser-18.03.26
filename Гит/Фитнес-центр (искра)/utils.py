import re
from datetime import datetime
from tkinter import messagebox

def validate_email(email):
    if not email or not email.strip():
        return True
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))


def validate_phone(phone):
    if not phone or not phone.strip():
        return False
    digits = re.sub(r'\D', '', phone.strip())
    return len(digits) >= 10


def validate_date(date_str, date_format='%d.%m.%Y'):
    if not date_str or not date_str.strip():
        return False
    
    try:
        datetime.strptime(date_str.strip(), date_format)
        return True
    except ValueError:
        return False


def validate_time(time_str, time_format='%H:%M'):
    if not time_str or not time_str.strip():
        return False
    
    try:
        datetime.strptime(time_str.strip(), time_format)
        return True
    except ValueError:
        return False


def validate_required_field(value, field_name):
    if not value or not str(value).strip():
        return False, f"Поле '{field_name}' обязательно для заполнения"
    return True, None


def validate_rating(rating_str):
    if not rating_str or not rating_str.strip():
        return True, None, None
    
    try:
        rating = float(rating_str.strip())
        if not (1.0 <= rating <= 5.0):
            return False, None, "Рейтинг должен быть числом от 1.0 до 5.0"
        return True, rating, None
    except ValueError:
        return False, None, "Рейтинг должен быть числом от 1.0 до 5.0"


def validate_positive_integer(value, field_name):
    if not value or not str(value).strip():
        return False, None, f"Поле '{field_name}' обязательно для заполнения"
    
    try:
        int_value = int(str(value).strip())
        if int_value <= 0:
            return False, None, f"Поле '{field_name}' должно быть положительным числом"
        return True, int_value, None
    except ValueError:
        return False, None, f"Поле '{field_name}' должно быть целым числом"


def show_error(message, title="Ошибка"):
    messagebox.showerror(title, message)

def show_success(message, title="Успех"):
    messagebox.showinfo(title, message)

def show_warning(message, title="Предупреждение"):
    messagebox.showwarning(title, message)

def format_date_for_display(date_value):
    if date_value is None:
        return ""
    
    if isinstance(date_value, datetime):
        return date_value.strftime('%d.%m.%Y')
    
    if isinstance(date_value, str):
        return date_value
    
    return str(date_value)


def normalize_text(text):
    if text is None:
        return ""
    normalized = str(text).strip().lower()
    normalized = normalized.replace('ё', 'е')
    return normalized

