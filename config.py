WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
WINDOW_TITLE = "SecurGuard — Охранная система"

# Цвета (RGB)
COLORS = {
    "BACKGROUND": (40, 44, 52),      # Темно-серый фон
    "PANEL": (56, 61, 72),           # Панель управления
    "BUTTON": (97, 175, 239),        # Кнопки
    "BUTTON_HOVER": (130, 200, 255), # Кнопка при наведении
    "BUTTON_TEXT": (255, 255, 255),  # Текст на кнопках
    "STATUS_OK": (46, 204, 113),     # Зеленый — норма
    "STATUS_ALARM": (231, 76, 60),   # Красный — тревога
    "STATUS_ARMED": (241, 196, 15),  # Желтый — система активна
    "STATUS_DISARMED": (149, 165, 166), # Серый — система неактивна
    "TEXT_PRIMARY": (236, 240, 241), # Белый текст
    "TEXT_SECONDARY": (189, 195, 199), # Светло-серый текст
    "BORDER": (149, 165, 166),       # Границы
}

LOG_MAX_ENTRIES = 1000
LOG_FILE = "data/event_log.json"
STATE_FILE = "data/system_state.json"