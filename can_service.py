# can_service.py
import can, threading, time
class CANBusMock:
    def __init__(self, interface="vcan0"):
        try:
            self.bus = can.interface.Bus(interface, bustype='socketcan')
            self.available=True
        except:
            self.bus=None; self.available=False
        self.listeners=[]; self._running=False
    def start(self):
        if not self.available: return
        self._running=True
        threading.Thread(target=self._rx_loop,daemon=True).start()
    def _rx_loop(self):
        while self._running:
            msg=self.bus.recv(timeout=1)
            if msg:
                for cb in self.listeners: cb({"id":msg.arbitration_id,"data":list(msg.data)})
    def register_listener(self,cb): self.listeners.append(cb)
    def send_can(self,message):
        payload=message.payload
        if isinstance(payload,(bytes,bytearray)): data=list(payload[:8])
        elif isinstance(payload,list): data=payload[:8]
        else: data=list(str(payload).encode()[:8])
        if not self.available:
            print("[CAN simulated]",data); return
        can_msg=can.Message(arbitration_id=0x200,data=bytes(data),is_extended_id=False)
        self.bus.send(can_msg)
