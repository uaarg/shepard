"""
Builds the telemetry packet for the AEAC comp server.

Format is from the server docs (https://aeac.mylonics.com/#/connect, "TX - you send").
Emu gets this same packet (#104) so it can forward it as-is if we lose the
server, and #93 can use it when it sends to the server.
"""

from typing import Any, Dict

from .telemetry_service import TelemetryState


def build_telemetry_packet(state: TelemetryState) -> Dict[str, Any]:
    """Turn a TelemetryState into the server packet. Anything unknown is sent as null."""
    battery = state.battery_percent
    return {
        "action": "telemetry",
        "data": {
            "uavId": state.uav_id,
            "unixTime": state.timestamp,                          # unix s, GPS time
            "latitude": state.latitude,                           # deg
            "longitude": state.longitude,                         # deg
            "altitudeAGL": state.altitude_agl,                    # m
            "horizontalPositionAccuracy": state.horizontal_accuracy,  # m
            "verticalPositionAccuracy": state.vertical_accuracy,      # m
            # int in TelemetryState, but the server wants a float
            "batteryPercentage": None if battery is None else float(battery),  # 0-100
            "mode": state.flight_mode,                            # off/idle/link-lost/failsafe/armed-pilot/armed-automatic
            "rcLinkStatus": state.rc_link_quality,                # 0-1
            "telemetryLinkStatus": state.telemetry_link_quality,  # 0-1
        },
    }
