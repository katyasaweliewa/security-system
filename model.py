import random
import json
import datetime
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import os


class Sensor(ABC):
    """Абстрактный базовый класс для всех датчиков."""
    
    def __init__(self, sensor_id: str, zone: str):
        self.id = sensor_id
        self.zone = zone
        self.is_triggered = False
        self.last_checked = None
        self.type = "unknown"
    
    @abstractmethod
    def check(self) -> bool:
        """Проверяет состояние датчика. Возвращает True, если сработал."""
        pass
    
    def trigger(self):
        self.is_triggered = True
        self.last_checked = datetime.datetime.now()
    
    def reset(self):
        self.is_triggered = False
        self.last_checked = datetime.datetime.now()
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "zone": self.zone,
            "type": self.type,
            "is_triggered": self.is_triggered,
            "last_checked": self.last_checked.isoformat() if self.last_checked else None,
        }


class MotionSensor(Sensor):
    """Датчик движения с настраиваемой чувствительностью."""
    
    def __init__(self, sensor_id: str, zone: str, sensitivity: int = 5):
        super().__init__(sensor_id, zone)
        self.sensitivity = max(1, min(10, sensitivity))
        self.type = "motion"
    
    def check(self) -> bool:
        if random.randint(1, 10) <= self.sensitivity:
            self.trigger()
        else:
            self.reset()
        return self.is_triggered


class DoorSensor(Sensor):
    """Датчик открытия двери."""
    
    def __init__(self, sensor_id: str, zone: str):
        super().__init__(sensor_id, zone)
        self.type = "door"
        self.is_open = False
    
    def check(self) -> bool:
        self.is_open = random.choice([True, False])
        if self.is_open:
            self.trigger()
        else:
            self.reset()
        return self.is_triggered


class EventLogger:
    """Класс для управления журналом событий."""
    
    def __init__(self, log_file: str = "data/event_log.json", max_entries: int = 1000):
        self.log_file = log_file
        self.max_entries = max_entries
        self.events: List[Dict[str, Any]] = []
        self._ensure_directory_exists()
        self.load()
    
    def _ensure_directory_exists(self):
        directory = os.path.dirname(self.log_file)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def add_event(self, message: str, event_type: str = "info"):
        timestamp = datetime.datetime.now().isoformat()
        entry = {"timestamp": timestamp, "type": event_type, "message": message}
        self.events.append(entry)
        if len(self.events) > self.max_entries:
            self.events = self.events[-self.max_entries:]
        self.save()
        return entry
    
    def get_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self.events[-limit:] if limit > 0 else self.events
    
    def save(self):
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(self.events, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения журнала: {e}")
    
    def load(self):
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    self.events = json.load(f)
        except Exception as e:
            print(f"Ошибка загрузки журнала: {e}")
            self.events = []


class SecuritySystem:
    """Главный класс, управляющий системой охраны."""
    
    def __init__(self):
        self.sensors: List[Sensor] = []
        self.is_armed: bool = False
        self.event_logger = EventLogger()
        self.state_file = "data/system_state.json"
        self._init_sensors()
        self._load_state()
        self.event_logger.add_event("Система инициализирована", "system")
    
    def _init_sensors(self):
        zones = ["Main Hall", "Office 1", "Office 2", "Corridor", "Server Room"]
        for i in range(5):
            self.sensors.append(MotionSensor(f"MOT-{i+1}", random.choice(zones), random.randint(3, 8)))
        door_zones = ["Main Entrance", "Back Door", "Server Room Door"]
        for i in range(3):
            self.sensors.append(DoorSensor(f"DOOR-{i+1}", door_zones[i]))
    
    def _load_state(self):
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.is_armed = data.get("is_armed", False)
        except Exception as e:
            print(f"Ошибка загрузки состояния: {e}")
    
    def _save_state(self):
        try:
            self._ensure_directory_exists()
            data = {"is_armed": self.is_armed, "timestamp": datetime.datetime.now().isoformat()}
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения состояния: {e}")
    
    def _ensure_directory_exists(self):
        directory = os.path.dirname(self.state_file)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def arm_system(self):
        self.is_armed = True
        self.event_logger.add_event("Система активирована", "system")
        self._save_state()
    
    def disarm_system(self):
        self.is_armed = False
        self.event_logger.add_event("Система деактивирована", "system")
        self._save_state()
    
    def check_sensors(self) -> bool:
        triggered = []
        for sensor in self.sensors:
            if sensor.check():
                triggered.append(sensor)
        if self.is_armed and triggered:
            sensor_ids = [s.id for s in triggered]
            self.event_logger.add_event(f"ТРЕВОГА! Датчики: {', '.join(sensor_ids)}", "alarm")
            return True
        return False
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "is_armed": self.is_armed,
            "sensor_count": len(self.sensors),
            "triggered_count": sum(1 for s in self.sensors if s.is_triggered),
            "sensors": [
                {"id": s.id, "zone": s.zone, "type": s.type, "is_triggered": s.is_triggered}
                for s in self.sensors
            ],
            "last_events": self.event_logger.get_events(10),
        }
    
    def save_state(self):
        self._save_state()
        self.event_logger.add_event("Состояние сохранено", "system")
    
    def load_state(self) -> bool:
        try:
            self._load_state()
            self.event_logger.add_event("Состояние загружено", "system")
            return True
        except Exception as e:
            self.event_logger.add_event(f"Ошибка загрузки: {e}", "error")
            return False
    
    def reset_all_sensors(self):
        for sensor in self.sensors:
            sensor.reset()
        self.event_logger.add_event("Все датчики сброшены", "system")