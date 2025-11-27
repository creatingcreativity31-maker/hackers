# health_service.py
import psutil, time, threading, random
class HealthService:
    def __init__(self,interval=1): self.interval=interval; self.latest={}; self._running=False
    def start(self):
        self._running=True
        threading.Thread(target=self._loop,daemon=True).start()
    def _loop(self):
        while self._running:
            self.latest={
                "cpu":psutil.cpu_percent(),
                "mem":psutil.virtual_memory().percent,
                "battery":80+random.uniform(-5,5)
            }
            time.sleep(self.interval)
    def get(self): return self.latest
