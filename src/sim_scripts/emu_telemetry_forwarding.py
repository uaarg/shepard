"""
SITL test for #104: sends telemetry to Emu once a second.
Only reads telemetry, doesn't arm or move the drone.

run SITL, then:  PYTHONPATH=. python src/sim_scripts/emu_telemetry_forwarding.py
then connect emu to this machine (port 8080, /ws) and you should see a
{"type": "telemetry", ...} message come in every second
"""

import logging
import time

from mavctl import Navigator

from src.modules.emu import Emu
from src.modules.telemetry import EmuTelemetryForwarder, TelemetryService

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

CONN_STR = "tcp:127.0.0.1:14550"

# TODO: placeholder, need to check what uavId we're registered as
UAV_ID = "UAARG"

telemetry = TelemetryService(Navigator(ip=CONN_STR), uav_id=UAV_ID)
telemetry.start()

emu = Emu("res")
emu.start_comms()

forwarder = EmuTelemetryForwarder(telemetry, emu)
forwarder.start()

try:
    while True:
        time.sleep(1.0)
except KeyboardInterrupt:
    pass
finally:
    forwarder.stop()
    telemetry.stop()
