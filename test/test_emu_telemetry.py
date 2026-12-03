# tests for #104 (sending telemetry to emu). no drone or emu needed

import json

from src.modules.emu import Emu
from src.modules.telemetry import EmuTelemetryForwarder, TelemetryService, TelemetryState, build_telemetry_packet

# required fields from the server docs (https://aeac.mylonics.com/#/connect)
SERVER_FIELDS = {
    "uavId", "unixTime", "latitude", "longitude", "altitudeAGL",
    "horizontalPositionAccuracy", "verticalPositionAccuracy",
    "batteryPercentage", "mode", "rcLinkStatus", "telemetryLinkStatus",
}


def test_packet_has_server_fields():
    state = TelemetryState(uav_id="UAARG", latitude=50.1, longitude=-110.7, battery_percent=87,
                           flight_mode="armed-automatic")
    packet = build_telemetry_packet(state)

    assert packet["action"] == "telemetry"
    assert set(packet["data"]) == SERVER_FIELDS
    assert packet["data"]["latitude"] == 50.1
    assert packet["data"]["mode"] == "armed-automatic"
    # int in TelemetryState, the server wants a float
    assert packet["data"]["batteryPercentage"] == 87.0
    assert isinstance(packet["data"]["batteryPercentage"], float)


def test_unknown_values_are_null():
    packet = build_telemetry_packet(TelemetryState(uav_id="UAARG"))

    assert packet["data"]["latitude"] is None
    assert packet["data"]["batteryPercentage"] is None


def test_emu_drops_telemetry_while_disconnected():
    emu = Emu("res")  # never started so it is not connected
    emu.send_telemetry({"action": "telemetry", "data": {}})

    assert emu._send_queue.empty()


def test_emu_queues_telemetry_while_connected():
    emu = Emu("res")
    emu._is_connected = True
    packet = {"action": "telemetry", "data": {"uavId": "UAARG"}}
    emu.send_telemetry(packet)

    assert json.loads(emu._send_queue.get_nowait()) == {"type": "telemetry", "packet": packet}


def test_forwarder_sends_current_state_to_emu():
    # real TelemetryService, just never started (no drone), with a state filled in by hand
    telemetry = TelemetryService(None, uav_id="UAARG")
    telemetry._state = TelemetryState(uav_id="UAARG", latitude=50.1, longitude=-110.7)
    emu = Emu("res")
    emu._is_connected = True

    EmuTelemetryForwarder(telemetry, emu).forward_once()

    message = json.loads(emu._send_queue.get_nowait())
    assert message["type"] == "telemetry"
    assert message["packet"]["data"]["uavId"] == "UAARG"
    assert message["packet"]["data"]["latitude"] == 50.1
