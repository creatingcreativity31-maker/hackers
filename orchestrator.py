# orchestrator.py
import time, threading
from nscf import NSCFRouter, Message
from can_service import CANBusMock
from health_service import HealthService
from telemetry_service import TelemetryService
from watchdog_service import WatchdogService
from api_service import create_api

class Buses:
    def __init__(self,canbus): self.can=canbus
    def send_can(self,msg): self.can.send_can(msg)
    def send_eth(self,msg): print("[ETH]",msg.type,msg.payload)
    def send_lvds(self,msg): print("[LVDS]",msg.type)
    def send_optical(self,msg): print("[OPT]",msg.type)

def main():
    canbus=CANBusMock("vcan0"); canbus.start()
    health=HealthService(); health.start()
    watchdog=WatchdogService(); watchdog.start()

    mode={"m":"GREEN"}
    def set_s(m): mode["m"]=m
    def get_s(): return "RED" if watchdog.get_state()=="RED" else mode["m"]

    buses=Buses(canbus)
    router=NSCFRouter(buses,get_s); router.start()

    TelemetryService(router,health).start()
    create_api(health.get,set_s,get_s)

    # heartbeat simulator
    def hb():
        while True:
            router.send(Message("P2","S1","heartbeat",[1],1))
            time.sleep(1)
    threading.Thread(target=hb,daemon=True).start()

    print("Running S1 simulation at http://localhost:5000/health")
    while True: time.sleep(1)

if __name__=="__main__": main()
