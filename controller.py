import time
from model import SecuritySystem
from view import View


class Controller:
    """Контроллер системы охранной системы."""
    
    def __init__(self):
        self.system = SecuritySystem()
        self.view = View()
        self.running = True
        self.update_interval = 1.0
        self._last_update = 0
        self._is_updating = False
    
    def run(self):
        print("SecurGuard запущен. Нажмите ESC для выхода.")
        while self.running and self.view.running:
            current_time = time.time()
            command = self.view.handle_events()
            if command:
                self._handle_command(command)
            if current_time - self._last_update >= self.update_interval:
                self._update_system()
                self._last_update = current_time
            if self.view.needs_update:
                status = self.system.get_status()
                self.view.draw(status)
            time.sleep(0.01)
        self.shutdown()
    
    def _handle_command(self, command: dict):
        action = command.get("action", "")
        if action == "arm":
            self.system.arm_system()
            self.view.set_needs_update()
            print("Система активирована")
        elif action == "disarm":
            self.system.disarm_system()
            self.view.set_needs_update()
            print("Система деактивирована")
        elif action == "save":
            self.system.save_state()
            self.view.set_needs_update()
            print("Состояние сохранено")
        elif action == "load":
            self.system.load_state()
            self.view.set_needs_update()
            print("Состояние загружено")
        elif action == "reset":
            self.system.reset_all_sensors()
            self.view.set_needs_update()
            print("Датчики сброшены")
        elif action == "quit":
            self.running = False
            print("Завершение работы...")
    
    def _update_system(self):
        if self._is_updating:
            return
        self._is_updating = True
        try:
            self.system.check_sensors()
            self.view.set_needs_update()
        except Exception as e:
            print(f"Ошибка обновления системы: {e}")
        finally:
            self._is_updating = False
    
    def shutdown(self):
        print("Сохранение состояния перед выходом...")
        self.system.save_state()
        self.view.close()
        print("Работа завершена.")