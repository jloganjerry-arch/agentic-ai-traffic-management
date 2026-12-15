from fastapi import APIRouter, Query, HTTPException
from app.data_providers import get_provider
from app.mqtt.mqtt_client import mqtt_client
from datetime import datetime

router = APIRouter(tags=["Hardware"])


@router.get("/hardware")
@router.get("/hardware/status")
@router.get("/api/hardware/status")
async def get_hardware_status():
    provider = get_provider()
    state = await provider.get_current_state()
    metrics = mqtt_client.get_comm_metrics()
    esp32_online = metrics["esp32_online"]
    rssi_val = metrics.get("esp32_rssi_dbm")

    return {
        "timestamp": datetime.now().isoformat(),
        "source": state.source,
        "confidence": state.confidence,
        "mqtt_broker_status": "CONNECTED" if metrics["broker_connected"] else "DISCONNECTED",
        "esp32_status": "ONLINE" if esp32_online else "OFFLINE",
        "esp32_watchdog_state": metrics.get("esp32_watchdog_state", "UNKNOWN"),
        "wifi_rssi": f"{rssi_val} dBm" if (esp32_online and rssi_val is not None) else "UNAVAILABLE (ESP32 OFFLINE)",
        "last_publish_time": mqtt_client.last_publish_time,
        "latest_ack": mqtt_client.latest_ack,
        "latest_rtt_ms": metrics.get("latest_rtt_ms"),
        "avg_rtt_ms": metrics.get("avg_rtt_ms"),
        "gpio_verification": mqtt_client.latest_gpio_verification,
        "comm_metrics": metrics,
        "comm_events": mqtt_client.get_comm_events(limit=20),
        "hardware_status": [hw.model_dump() for hw in state.hardware_status],
    }


@router.post("/hardware/override")
@router.post("/api/hardware/override")
@router.get("/hardware/test")
@router.get("/api/hardware/test")
async def manual_hardware_test(
    direction: str = Query("North", description="Approach direction (North, South, East, West)"),
    state: str = Query("GREEN", description="Signal state (GREEN, YELLOW, RED)"),
    duration: int = Query(30, description="Duration in seconds"),
):
    """
    Manual Signal Test Mode: Dispatches a single correlated command on traffic/signals/control.
    Reports genuine broker dispatch status without fabricating an ESP32 ACK.
    """
    valid_dirs = ["North", "South", "East", "West"]
    valid_states = ["GREEN", "YELLOW", "RED"]

    if direction not in valid_dirs:
        raise HTTPException(status_code=400, detail=f"Invalid direction. Must be one of {valid_dirs}")
    if state not in valid_states:
        raise HTTPException(status_code=400, detail=f"Invalid state. Must be one of {valid_states}")

    res = mqtt_client.publish_manual_override(direction, state, duration)
    dispatched = bool(res.get("dispatched_to_broker"))
    return {
        "status": "DISPATCHED" if dispatched else "BROKER_OFFLINE",
        "message": (
            f"Command {res.get('command_id')} dispatched on traffic/signals/control for {direction} {state} ({duration}s)"
            if dispatched
            else "MQTT broker disconnected; manual test command was NOT transmitted to ESP32."
        ),
        "payload": res,
    }
