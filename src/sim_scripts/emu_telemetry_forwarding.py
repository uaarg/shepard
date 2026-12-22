"""
SITL test for #104: sends telemetry to Emu once a second.
Only reads telemetry, doesn't arm or move the drone.

run SITL (e.g. ~/uaarg/start-sim.sh), then:
    PYTHONPATH=. python src/sim_scripts/emu_telemetry_forwarding.py
(pass a custom MAVLink connection string as an argument or via SHEPARD_CONN_STR)
then connect emu to this machine (port 8080, /ws) and you should see a
{"type": "telemetry", ...} message come in every second
"""

import logging
import os
import sys
import time

from mavctl import Navigator

from src.modules.emu import Emu
from src.modules.telemetry import EmuTelemetryForwarder, TelemetryService

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

DEFAULT_CONN_STR = "udp:127.0.0.1:14551"
CONN_STR = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SHEPARD_CONN_STR", DEFAULT_CONN_STR)
EMU_IMG_DIR = "tmp"

# TODO: placeholder, need to check what uavId we're registered as
UAV_ID = "UAARG"

os.makedirs(EMU_IMG_DIR, exist_ok=True)

telemetry = TelemetryService(Navigator(ip=CONN_STR), uav_id=UAV_ID)
telemetry.start()

emu = Emu(EMU_IMG_DIR)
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
