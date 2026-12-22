import threading
from typing import Dict, Any, List

class SingletonMeta(type):
    """
    Thread-safe implementation of the Singleton Pattern.
    Guarantees only one instance exists across concurrent threads.
    """
    _instances: Dict[Any, Any] = {}
    _lock: threading.Lock = threading.Lock()

    def __call__(cls, *args, **kwargs):
        with cls._lock:
            if cls not in cls._instances:
                instance = super(SingletonMeta, cls).__call__(*args, **kwargs)
                cls._instances[cls] = instance
        return cls._instances[cls]


class AIServiceManager(metaclass=SingletonMeta):
    """
    Singleton AI Service Manager.
    Coordinates AI model strategies, caching, prompt chaining, and tracks
    execution telemetry for academic demonstration in vivas.
    """
    def __init__(self):
        self.total_generations = 0
        self.total_reflections = 0
        self.total_explanations = 0
        self.active_strategy_name = "deterministic"
        self.recent_activity_log: List[Dict[str, Any]] = []

    def log_action(self, action_type: str, details: Dict[str, Any]):
        self.recent_activity_log.append({
            "action": action_type,
            "details": details,
            "timestamp": details.get("timestamp")
        })
        if len(self.recent_activity_log) > 50:
            self.recent_activity_log.pop(0)

    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_generations": self.total_generations,
            "total_reflections": self.total_reflections,
            "total_explanations": self.total_explanations,
            "active_strategy": self.active_strategy_name,
            "singleton_instance_id": hex(id(self)),
            "recent_actions_count": len(self.recent_activity_log)
        }

# Global singleton instance
ai_service_manager = AIServiceManager()
