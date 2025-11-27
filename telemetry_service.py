# telemetry_service.py
import time, threading, json
from nscf import Message
class TelemetryService:
    def __init__(self,router,health,interval=3):
        self.router=router; self.health=health; self.interval=interval; self._running=False
    def start(self):
        self._running=True
        threading.Thread(target=self._loop,daemon=True).start()
    def _loop(self):
        while self._running:
            pkt=json.dumps({"ts":time.time(),"health":self.health.get()}).encode()
            self.router.send(Message("S1","Cloud","telemetry",pkt,4))
            time.sleep(self.interval)
