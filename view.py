import pygame
from typing import List, Dict, Any
from config import COLORS, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE


class Button:
    """Класс кнопки."""
    
    def __init__(self, x: int, y: int, width: int, height: int, text: str, 
                 color: tuple, text_color: tuple, hover_color: tuple = None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.hover_color = hover_color or color
        self.is_hovered = False
        self._font = pygame.font.Font(None, 28)
        self._enabled = True
    
    def draw(self, surface: pygame.Surface):
        color = self.hover_color if self.is_hovered else self.color
        if not self._enabled:
            color = (100, 100, 100)
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLORS["BORDER"], self.rect, 2, border_radius=8)
        text_surface = self._font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self._enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False


class View:
    """Главный класс графического интерфейса."""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.needs_update = True
        self._font_large = pygame.font.Font(None, 36)
        self._font_medium = pygame.font.Font(None, 28)
        self._font_small = pygame.font.Font(None, 22)
        self._init_buttons()
    
    def _init_buttons(self):
        btn_width = 160
        btn_height = 45
        y = 20
        spacing = 15
        x_start = 20
        
        self.buttons = {
            "arm": Button(x_start, y, btn_width, btn_height, "Активировать", 
                         COLORS["STATUS_OK"], COLORS["BUTTON_TEXT"]),
            "disarm": Button(x_start + btn_width + spacing, y, btn_width, btn_height, "Деактивировать",
                           COLORS["STATUS_ALARM"], COLORS["BUTTON_TEXT"]),
            "save": Button(x_start + 2*(btn_width + spacing), y, btn_width, btn_height, "Сохранить",
                         COLORS["BUTTON"], COLORS["BUTTON_TEXT"]),
            "load": Button(x_start + 3*(btn_width + spacing), y, btn_width, btn_height, "Загрузить",
                         COLORS["BUTTON"], COLORS["BUTTON_TEXT"]),
            "reset": Button(x_start + 4*(btn_width + spacing), y, btn_width, btn_height, "Сбросить",
                          COLORS["BUTTON"], COLORS["BUTTON_TEXT"]),
        }
    
    def draw(self, status: Dict[str, Any]):
        self.screen.fill(COLORS["BACKGROUND"])
        
        # Заголовок
        title = self._font_large.render("Система охраны SecurGuard", True, COLORS["TEXT_PRIMARY"])
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 10))
        self.screen.blit(title, title_rect)
        
        # Кнопки
        for button in self.buttons.values():
            button.draw(self.screen)
        
        # Статус системы
        status_y = 85
        status_color = COLORS["STATUS_ARMED"] if status["is_armed"] else COLORS["STATUS_DISARMED"]
        status_text = "АКТИВИРОВАНА" if status["is_armed"] else "ДЕАКТИВИРОВАНА"
        status_rect = pygame.Rect(20, status_y, WINDOW_WIDTH - 40, 55)
        pygame.draw.rect(self.screen, status_color, status_rect, border_radius=10)
        status_label = self._font_large.render(f"СТАТУС: {status_text}", True, COLORS["TEXT_PRIMARY"])
        self.screen.blit(status_label, status_label.get_rect(center=status_rect.center))
        
        # Датчики (слева)
        sensors_y = status_y + 75
        self._draw_sensors(status["sensors"], sensors_y)
        
        # Журнал событий (справа)
        self._draw_events(status.get("last_events", []), sensors_y)
        
        # Статистика (внизу)
        self._draw_stats(status)
        
        pygame.display.flip()
        self.needs_update = False
    
    def _draw_sensors(self, sensors: List[Dict[str, Any]], y: int):
        sensor_width = WINDOW_WIDTH // 2 - 30
        x = 20
        height = 45
        
        header = self._font_medium.render("Датчики", True, COLORS["TEXT_PRIMARY"])
        self.screen.blit(header, (x, y))
        y += 35
        
        for sensor in sensors:
            if sensor["is_triggered"]:
                color = COLORS["STATUS_ALARM"]
                status_text = "ТРЕВОГА!"
            else:
                color = COLORS["STATUS_OK"]
                status_text = "Норма"
            
            rect = pygame.Rect(x, y, sensor_width, height)
            pygame.draw.rect(self.screen, COLORS["PANEL"], rect, border_radius=5)
            
            indicator = pygame.Rect(x + 10, y + 5, 30, height - 10)
            pygame.draw.rect(self.screen, color, indicator, border_radius=5)
            
            name = f"{sensor['id']} ({sensor['type']})"
            zone = sensor["zone"]
            
            name_text = self._font_small.render(name, True, COLORS["TEXT_PRIMARY"])
            self.screen.blit(name_text, (x + 50, y + 5))
            
            zone_text = self._font_small.render(f"Зона: {zone}", True, COLORS["TEXT_SECONDARY"])
            self.screen.blit(zone_text, (x + 50, y + 22))
            
            status_text_surf = self._font_small.render(status_text, True, color)
            self.screen.blit(status_text_surf, (x + sensor_width - 80, y + 12))
            
            y += height + 5
    
    def _draw_events(self, events: List[Dict[str, Any]], events_y: int):
        width = WINDOW_WIDTH // 2 - 30
        height = WINDOW_HEIGHT - events_y - 60
        x = WINDOW_WIDTH // 2 + 20
        y = events_y
        
        header = self._font_medium.render("Журнал событий", True, COLORS["TEXT_PRIMARY"])
        self.screen.blit(header, (x, y))
        y += 35
        
        log_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, COLORS["PANEL"], log_rect, border_radius=5)
        
        event_y = y + 10
        max_events = (height - 20) // 25
        
        for event in events[-max_events:]:
            timestamp = event.get("timestamp", "")[:16]
            message = event.get("message", "")
            
            event_type = event.get("type", "info")
            if event_type == "alarm":
                color = COLORS["STATUS_ALARM"]
            elif event_type == "system":
                color = COLORS["STATUS_ARMED"]
            else:
                color = COLORS["TEXT_SECONDARY"]
            
            text = f"{timestamp} {message}"
            event_text = self._font_small.render(text, True, color)
            
            if event_text.get_width() > width - 20:
                text = text[:40] + "..."
                event_text = self._font_small.render(text, True, color)
            
            self.screen.blit(event_text, (x + 10, event_y))
            event_y += 25
            
            if event_y > y + height - 20:
                break
    
    def _draw_stats(self, status: Dict[str, Any]):
        y = WINDOW_HEIGHT - 40
        stats = [
            f"Всего датчиков: {status.get('sensor_count', 0)}",
            f"Сработало: {status.get('triggered_count', 0)}",
            f"Записей в журнале: {len(status.get('last_events', []))}"
        ]
        x_start = 20
        spacing = 200
        
        for i, stat in enumerate(stats):
            text = self._font_small.render(stat, True, COLORS["TEXT_SECONDARY"])
            self.screen.blit(text, (x_start + i * spacing, y))
    
    def handle_events(self) -> Dict[str, str]:
        result = {}
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return {"action": "quit"}
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
                return {"action": "quit"}
            for key, button in self.buttons.items():
                if button.handle_event(event):
                    return {"action": key}
        return result
    
    def set_needs_update(self):
        self.needs_update = True
    
    def close(self):
        pygame.quit()