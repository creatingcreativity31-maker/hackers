# nscf.py
import heapq, time, threading
class Message:
    def __init__(self, src, dest, mtype, payload, priority=5, ts=None):
        self.src=src; self.dest=dest; self.type=mtype; self.payload=payload
        self.priority=priority; self.ts=ts or time.time()
    def __repr__(self): return f"<Msg p={self.priority} t={self.type}>"
class NSCFQueue:
    def __init__(self): self._lock=threading.Lock(); self._heap=[]
    def push(self,msg): 
        with self._lock: heapq.heappush(self._heap,(msg.priority,msg.ts,msg))
    def pop(self):
        with self._lock:
            return heapq.heappop(self._heap)[2] if self._heap else None
class NSCFRouter:
    def __init__(self,buses,safety_state_getter):
        self.q=NSCFQueue(); self.buses=buses; self.get_safety_state=safety_state_getter
        self._running=False
    def start(self):
        self._running=True
        threading.Thread(target=self._loop,daemon=True).start()
    def send(self,msg): self.q.push(msg)
    def _safety_filter(self,msg):
        mode=self.get_safety_state()
        if mode=="BLACK": return msg.type in ("emergency","shutdown")
        if mode=="RED": return msg.type in ("emergency","heartbeat","stop","power")
        if mode=="AMBER" and msg.priority>=4 and msg.type in ("telemetry","logs","camera"):
            return False
        return True
    def _select_bus(self,msg):
        if msg.type in ("motor_cmd","stop"): return "CAN"
        if msg.type in ("telemetry","logs","ota","cloud"): return "ETH"
        if msg.type in ("camera","depth_frame"): return "LVDS"
        if msg.type in ("emergency","shutdown"): return "CAN"
        return "ETH"
    def _route(self,msg):
        bus=self._select_bus(msg)
        try:
            getattr(self.buses,f"send_{bus.lower()}")(msg)
        except: self.buses.send_eth(msg)
    def _loop(self):
        while self._running:
            msg=self.q.pop()
            if msg and self._safety_filter(msg): self._route(msg)
            time.sleep(0.0005)
