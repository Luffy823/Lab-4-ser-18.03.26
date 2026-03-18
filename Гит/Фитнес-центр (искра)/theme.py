import tkinter as tk

GREEN_THEME = {
    'bg_primary': '#E8F5E9',
    'bg_secondary': '#C8E6C9',
    'bg_accent': '#A5D6A7',
    'bg_dark': '#66BB6A',
    'text_primary': '#1B5E20',
    'text_secondary': '#2E7D32',
    'text_light': '#4CAF50',
    'btn_success': '#4CAF50',
    'btn_success_hover': '#66BB6A',
    'btn_warning': '#FFC107',
    'btn_danger': '#F44336',
    'btn_info': '#2196F3',
    'btn_secondary': '#81C784',
    'border': '#81C784',
    'border_light': '#C8E6C9',
    'table_header': '#66BB6A',
    'table_row_even': '#F1F8E9',
    'table_row_odd': '#FFFFFF',
    'status_success': '#4CAF50',
    'status_warning': '#FF9800',
    'status_error': '#F44336',
    'status_info': '#2196F3',
}

FONTS = {
    'title': ('Arial', 16, 'bold'),
    'heading': ('Arial', 14, 'bold'),
    'subheading': ('Arial', 12, 'bold'),
    'body': ('Arial', 10),
    'small': ('Arial', 9, 'italic'),
}

def apply_theme_to_window(window):
    window.configure(bg=GREEN_THEME['bg_primary'])

def create_styled_button(parent, text, command, btn_type='success', width=12):
    color_map = {
        'success': GREEN_THEME['btn_success'],
        'warning': GREEN_THEME['btn_warning'],
        'danger': GREEN_THEME['btn_danger'],
        'info': GREEN_THEME['btn_info'],
        'secondary': GREEN_THEME['btn_secondary'],
    }
    
    bg_color = color_map.get(btn_type, GREEN_THEME['btn_success'])
    
    button = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg_color,
        fg='white',
        font=FONTS['body'],
        width=width,
        relief='raised',
        bd=2,
        cursor='hand2',
        activebackground=GREEN_THEME.get(f'btn_{btn_type}_hover', bg_color),
        activeforeground='white'
    )
    return button

def create_styled_label(parent, text, font_type='body', fg_color=None):
    if fg_color is None:
        fg_color = GREEN_THEME['text_primary']
    
    label = tk.Label(
        parent,
        text=text,
        font=FONTS.get(font_type, FONTS['body']),
        fg=fg_color,
        bg=GREEN_THEME['bg_primary']
    )
    return label

def create_styled_frame(parent, bg_color=None):
    if bg_color is None:
        bg_color = GREEN_THEME['bg_primary']
    
    frame = tk.Frame(parent, bg=bg_color)
    return frame

