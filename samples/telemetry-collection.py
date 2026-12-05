from dataclasses import fields
from mavctl import Navigator
from src.modules.telemetry.telemetry_service import TelemetryService, TelemetryState
import time

CONN_STR = "tcp:127.0.0.1:14550"

drone = Navigator(ip=CONN_STR)

telem_collector = TelemetryService(navigator=drone, uav_id="67")
telem_collector.start()

while True:
    telem = telem_collector.read()
    for field in fields(telem):
        value = getattr(telem, field.name)
        print(f"{field.name}: {value} (type: {field.type})")

    time.sleep(1)
