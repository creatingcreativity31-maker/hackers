# watchdog_service.py
import time, threading
class WatchdogService:
    def __init__(self,timeout=5):
        self.timeout=timeout; self.last=time.time(); self.failsafe=False; self._running=False
    def start(self):
        self._running=True
        threading.Thread(target=self._loop,daemon=True).start()
    def heartbeat(self): self.last=time.time(); self.failsafe=False
    def _loop(self):
        while self._running:
            if time.time()-self.last>self.timeout: self.failsafe=True
            time.sleep(0.5)
    def get_state(self): return "RED" if self.failsafe else "GREEN"
