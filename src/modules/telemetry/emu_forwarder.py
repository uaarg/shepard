"""
Sends our telemetry to Emu once a second (#104).

Emu is the backup link to the comp server, so it gets the same packet we send
the server, all the time (not just after we lose the server). That way it can
tell when our link has dropped and take over.
"""

import logging
import threading
from typing import Optional

from src.modules.emu import Emu

from .packet import build_telemetry_packet
from .telemetry_service import TelemetryService

LOGGER = logging.getLogger(__name__)


class EmuTelemetryForwarder:
    """Background thread that sends the latest telemetry packet to Emu."""

    # same rate the server wants (1-2 Hz)
    PERIOD_S = 1.0

    def __init__(self, telemetry: TelemetryService, emu: Emu):
        self._telemetry = telemetry
        self._emu = emu
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if self._thread is not None:
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, name="emu-telemetry-forwarder", daemon=True)
        self._thread.start()

    def stop(self, timeout_s: float = 2.0) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout_s)
            self._thread = None

    def forward_once(self) -> None:
        self._emu.send_telemetry(build_telemetry_packet(self._telemetry.read()))

    def _run(self) -> None:
        while not self._stop_event.is_set():
            try:
                self.forward_once()
            except Exception:  # pylint: disable=broad-exception-caught
                # don't let one bad read kill the thread
                LOGGER.exception("Forwarding telemetry to Emu failed")
            # wait() instead of sleep() so stop() doesn't have to wait a full second
            self._stop_event.wait(self.PERIOD_S)
