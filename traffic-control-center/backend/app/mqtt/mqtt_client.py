import json
import os
import threading
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.logger import logger

try:
    import paho.mqtt.client as mqtt

    PAHO_AVAILABLE = True
except ImportError:
    PAHO_AVAILABLE = False

# Authoritative Stage 3 MQTT Topics (unified across Python backend and ESP32 firmware)
TOPIC_CONTROL = "traffic/signals/control"
TOPIC_STATUS = "traffic/signals/status"
TOPIC_HEARTBEAT = "traffic/system/heartbeat"
TOPIC_LOGS = "traffic/system/logs"
TOPIC_ACK = "traffic/esp32/ack"
TOPIC_DECISIONS = "traffic/system/decisions"

# Verified 12-pin ESP32 GPIO Mapping matching esp32_traffic_controller.ino
ESP32_GPIO_PIN_MAP: Dict[str, Dict[str, int]] = {
    "north": {"red": 25, "yellow": 26, "green": 27},
    "south": {"red": 32, "yellow": 33, "green": 14},
    "east": {"red": 13, "yellow": 23, "green": 22},
    "west": {"red": 21, "yellow": 19, "green": 18},
}


def build_expected_gpio(approach_states: Dict[str, str]) -> Dict[str, Dict[str, int]]:
    """Computes expected HIGH(1)/LOW(0) pin levels for all 12 ESP32 LEDs from approach colors."""
    expected: Dict[str, Dict[str, int]] = {}
    for direction, pins in ESP32_GPIO_PIN_MAP.items():
        color = str(approach_states.get(direction, "RED")).strip().upper()
        expected[direction] = {
            f"pin_{pins['green']}_green": 1 if color == "GREEN" else 0,
            f"pin_{pins['yellow']}_yellow": 1 if color == "YELLOW" else 0,
            f"pin_{pins['red']}_red": 1 if color not in ("GREEN", "YELLOW") else 0,
        }
    return expected


def normalize_phase_cmd(phase_cmd: str) -> str:
    """Normalizes backend phase strings so SUMO/Python/ESP32 use identical identifiers."""
    normalized = str(phase_cmd).strip().upper().replace(" ", "_")
    alias_map = {
        "WE_GREEN": "EW_GREEN",
        "WE_YELLOW": "EW_YELLOW",
    }
    return alias_map.get(normalized, normalized)


class HardwareMQTTClient:
    """
    MQTT Communication Bridge for ESP32 Traffic Signal Controllers (Stage 3 Synchronized).

    - Publishes single deduplicated phase commands to `traffic/signals/control` with unique `command_id`
    - Correlates genuine ESP32 ACKs on `traffic/esp32/ack` by `command_id`
    - Computes real round-trip latency (RTT ms) without hardcoded or synthetic delays
    - Monitors genuine ESP32 heartbeats + MQTT LWT on `traffic/system/heartbeat`
    - Tracks command timeouts and reported 12-pin GPIO verification states
    """

    def __init__(self, host: Optional[str] = None, port: Optional[int] = None):
        self.host = host or settings.MQTT_BROKER_HOST
        self.port_num = port or settings.MQTT_BROKER_PORT
        self.connected: bool = False
        self.esp32_connected: bool = False
        self.client = None

        self._lock = threading.RLock()
        self._cmd_seq: int = 0
        self._current_phase: Optional[str] = None
        self._last_phase_publish_time: float = 0.0
        self.keepalive_interval_s: float = 4.0
        self.command_timeout_s: float = 5.0
        self.heartbeat_timeout_s: float = 6.0

        self.latest_decision_published: Optional[Dict[str, Any]] = None
        self.latest_control_payload: Optional[Dict[str, Any]] = None
        self.latest_ack: Optional[Dict[str, Any]] = None
        self.last_ack_epoch: Optional[float] = None
        self.last_publish_time: Optional[str] = None
        self.last_command_id: Optional[str] = None

        self.last_heartbeat_epoch: Optional[float] = None
        self.last_heartbeat_payload: Optional[Dict[str, Any]] = None
        self.esp32_rssi: Optional[int] = None
        self.esp32_watchdog_state: str = "UNKNOWN"
        self.latest_rtt_ms: Optional[float] = None
        self.latest_gpio_verification: Optional[Dict[str, Any]] = None

        self._pending_commands: Dict[str, Dict[str, Any]] = {}
        self.rtt_history: List[Dict[str, Any]] = []
        self.comm_events: List[Dict[str, Any]] = []
        self.commands_sent_count: int = 0
        self.acks_received_count: int = 0
        self.ack_timeout_count: int = 0
        self.heartbeat_count: int = 0

        if PAHO_AVAILABLE:
            try:
                unique_cid = f"TrafficControlCenterBackend_{os.getpid()}_{uuid.uuid4().hex[:6]}"
                try:
                    self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id=unique_cid)
                except (AttributeError, TypeError):
                    self.client = mqtt.Client(client_id=unique_cid)
                self.client.on_connect = self._on_connect
                self.client.on_disconnect = self._on_disconnect
                self.client.on_message = self._on_message
            except Exception as e:
                logger.warning(f"Failed to initialize paho-mqtt client: {e}")

    def _next_command_id(self) -> str:
        with self._lock:
            self._cmd_seq += 1
            return f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{self._cmd_seq:05d}"

    def _record_comm_event(self, event_type: str, detail: Dict[str, Any]) -> None:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            **detail,
        }
        with self._lock:
            self.comm_events.append(entry)
            if len(self.comm_events) > 100:
                self.comm_events.pop(0)

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        if rc == 0:
            self.connected = True
            logger.info(f"Connected to Mosquitto MQTT broker at {self.host}:{self.port_num}")
            try:
                client.subscribe([(TOPIC_ACK, 1), (TOPIC_HEARTBEAT, 1), (TOPIC_STATUS, 0), (TOPIC_LOGS, 0)])
                logger.info(f"Subscribed to MQTT topics: {TOPIC_ACK}, {TOPIC_HEARTBEAT}, {TOPIC_STATUS}")
                self._record_comm_event("BROKER_CONNECTED", {"host": self.host, "port": self.port_num})
            except Exception as e:
                logger.warning(f"MQTT subscription error: {e}")
        else:
            self.connected = False
            logger.warning(f"MQTT Connection returned code {rc}")

    def _on_disconnect(self, client, userdata, rc, properties=None):
        self.connected = False
        self.esp32_connected = False
        self._record_comm_event("BROKER_DISCONNECTED", {"rc": int(rc) if rc is not None else -1})
        logger.info("MQTT Client disconnected from broker")

    def _verify_gpio_states(
        self, expected_approaches: Optional[Dict[str, str]], reported_gpio: Any
    ) -> Dict[str, Any]:
        """Verifies ESP32-reported GPIO pin states against commanded approach colors & mutual exclusion."""
        if not isinstance(reported_gpio, dict):
            return {"gpio_verified": False, "reason": "No gpio_states object reported by ESP32"}

        # Check mutual exclusion directly from reported pins/states if present
        ns_green = False
        ew_green = False
        mismatches: List[str] = []

        for direction, pins in ESP32_GPIO_PIN_MAP.items():
            rep = reported_gpio.get(direction)
            if not isinstance(rep, dict):
                mismatches.append(f"{direction}:missing")
                continue

            g_val = int(rep.get("green", 0))
            y_val = int(rep.get("yellow", 0))
            r_val = int(rep.get("red", 0))

            if (g_val + y_val + r_val) != 1:
                mismatches.append(f"{direction}:multi_led({g_val},{y_val},{r_val})")

            if direction in ("north", "south") and g_val == 1:
                ns_green = True
            if direction in ("east", "west") and g_val == 1:
                ew_green = True

            if expected_approaches and direction in expected_approaches:
                exp_color = str(expected_approaches[direction]).upper()
                actual_color = "GREEN" if g_val == 1 else ("YELLOW" if y_val == 1 else "RED")
                if actual_color != exp_color:
                    mismatches.append(f"{direction}:expected={exp_color},actual={actual_color}")

        conflict = ns_green and ew_green
        if conflict:
            mismatches.append("CONFLICT_NS_EW_GREEN")

        return {
            "gpio_verified": (not conflict and len(mismatches) == 0),
            "conflict_detected": conflict,
            "mismatches": mismatches,
            "reported_gpio": reported_gpio,
        }

    def _on_message(self, client, userdata, msg):
        recv_perf = time.perf_counter()
        recv_epoch = time.time()
        try:
            payload_str = msg.payload.decode("utf-8", errors="replace")
            data = json.loads(payload_str)

            if msg.topic == TOPIC_ACK:
                command_id = data.get("command_id")
                decision_id = data.get("decision_id")
                applied_phase = data.get("applied_phase") or data.get("applied_signal")

                with self._lock:
                    pending = self._pending_commands.pop(command_id, None) if command_id else None

                rtt_ms: Optional[float] = None
                latency_measured = False
                expected_approaches = None
                phase_matched = None

                if pending is not None:
                    rtt_ms = round((recv_perf - pending["sent_perf"]) * 1000.0, 2)
                    latency_measured = True
                    expected_approaches = pending.get("approach_states")
                    exp_phase = pending.get("expected_phase")
                    if exp_phase and applied_phase:
                        phase_matched = normalize_phase_cmd(str(applied_phase)) == exp_phase

                gpio_check = self._verify_gpio_states(expected_approaches, data.get("gpio_states"))
                gpio_verified = bool(data.get("gpio_verified", False)) and gpio_check["gpio_verified"]

                ack_record = {
                    "event": data.get("event", "COMMAND_ACK"),
                    "command_id": command_id,
                    "decision_id": decision_id or (pending["decision_id"] if pending else None),
                    "status": data.get("status", "UNKNOWN"),
                    "applied_phase": applied_phase,
                    "applied_signal": applied_phase,
                    "applied_green_time": data.get("applied_green_time"),
                    "phase_matched": phase_matched,
                    "gpio_verified": gpio_verified,
                    "gpio_check": gpio_check,
                    "watchdog_state": data.get("watchdog_state"),
                    "uptime_ms": data.get("uptime_ms"),
                    "timestamp": datetime.now().isoformat(),
                    "latency_ms": rtt_ms,
                    "rtt_ms": rtt_ms,
                    "latency_measured": latency_measured,
                    "correlated": pending is not None,
                }

                with self._lock:
                    self.esp32_connected = True
                    self.last_ack_epoch = recv_epoch
                    self.latest_ack = ack_record
                    self.latest_gpio_verification = gpio_check
                    self.acks_received_count += 1
                    if rtt_ms is not None:
                        self.latest_rtt_ms = rtt_ms
                        self.rtt_history.append(
                            {
                                "timestamp": ack_record["timestamp"],
                                "command_id": command_id,
                                "rtt_ms": rtt_ms,
                                "phase": applied_phase,
                                "gpio_verified": gpio_verified,
                            }
                        )
                        if len(self.rtt_history) > 50:
                            self.rtt_history.pop(0)
                    if data.get("watchdog_state"):
                        self.esp32_watchdog_state = str(data.get("watchdog_state"))

                self._record_comm_event(
                    "ACK_RECEIVED",
                    {
                        "command_id": command_id,
                        "correlated": pending is not None,
                        "rtt_ms": rtt_ms,
                        "applied_phase": applied_phase,
                        "gpio_verified": gpio_verified,
                    },
                )
                logger.info(
                    f"[MQTT ACK] command_id={command_id} | correlated={pending is not None} | "
                    f"rtt_ms={rtt_ms} | phase={applied_phase} | gpio_verified={gpio_verified}"
                )

            elif msg.topic == TOPIC_HEARTBEAT:
                hb_status = str(data.get("status", "")).upper()
                with self._lock:
                    self.heartbeat_count += 1
                    self.last_heartbeat_payload = data
                    if hb_status == "OFFLINE":
                        self.esp32_connected = False
                        self.esp32_watchdog_state = str(data.get("reason", "LWT_OFFLINE"))
                        evt_type = "ESP32_LWT_OFFLINE"
                    else:
                        self.esp32_connected = True
                        self.last_heartbeat_epoch = recv_epoch
                        if "rssi" in data:
                            self.esp32_rssi = int(data["rssi"])
                        if "watchdog_state" in data:
                            self.esp32_watchdog_state = str(data["watchdog_state"])
                        if "gpio_states" in data:
                            self.latest_gpio_verification = self._verify_gpio_states(
                                self.latest_control_payload.get("approach_states")
                                if self.latest_control_payload
                                else None,
                                data.get("gpio_states"),
                            )
                        evt_type = "HEARTBEAT_RECEIVED"

                self._record_comm_event(
                    evt_type,
                    {
                        "device_id": data.get("device_id"),
                        "status": hb_status or "UNKNOWN",
                        "rssi": data.get("rssi"),
                        "watchdog_state": data.get("watchdog_state"),
                    },
                )
        except Exception as e:
            logger.warning(f"Error parsing incoming MQTT message on {msg.topic}: {e}")

    def connect(self):
        if self.client and not self.connected:
            try:
                self.client.connect_async(self.host, self.port_num, keepalive=60)
                self.client.loop_start()
            except Exception as e:
                logger.warning(f"MQTT Broker connection attempt failed ({e}). Broker offline.")

    def disconnect(self):
        if self.client:
            try:
                self.client.loop_stop()
                self.client.disconnect()
            except Exception:
                pass
        self.connected = False
        self.esp32_connected = False

    def check_timeouts(self) -> None:
        """Detects expired pending ACKs and stale ESP32 heartbeats without fabricating responses."""
        now_epoch = time.time()
        now_perf = time.perf_counter()
        timed_out_ids: List[str] = []

        with self._lock:
            for cid, entry in list(self._pending_commands.items()):
                if (now_perf - entry["sent_perf"]) > self.command_timeout_s:
                    timed_out_ids.append(cid)
                    self._pending_commands.pop(cid, None)
                    self.ack_timeout_count += 1

            hb_expired = (
                self.esp32_connected
                and self.last_heartbeat_epoch is not None
                and (now_epoch - self.last_heartbeat_epoch) > self.heartbeat_timeout_s
            )
            if hb_expired:
                self.esp32_connected = False
                self.esp32_watchdog_state = "HEARTBEAT_TIMEOUT"

        for cid in timed_out_ids:
            self._record_comm_event("ACK_TIMEOUT", {"command_id": cid, "timeout_s": self.command_timeout_s})
        if hb_expired:
            self._record_comm_event(
                "HEARTBEAT_TIMEOUT", {"timeout_s": self.heartbeat_timeout_s}
            )
            logger.warning("[MQTT HEARTBEAT] ESP32 heartbeat timeout exceeded; marking ESP32 OFFLINE.")

    def is_esp32_online(self) -> bool:
        self.check_timeouts()
        with self._lock:
            if not self.connected or not self.esp32_connected or self.last_heartbeat_epoch is None:
                return False
            return (time.time() - self.last_heartbeat_epoch) <= self.heartbeat_timeout_s

    def get_comm_metrics(self) -> Dict[str, Any]:
        self.check_timeouts()
        with self._lock:
            rtts = [item["rtt_ms"] for item in self.rtt_history if item.get("rtt_ms") is not None]
            avg_rtt = round(sum(rtts) / len(rtts), 2) if rtts else None
            hb_age_s = (
                round(max(0.0, time.time() - self.last_heartbeat_epoch), 2)
                if self.last_heartbeat_epoch is not None
                else None
            )
            return {
                "broker_connected": self.connected,
                "broker_host": self.host,
                "broker_port": self.port_num,
                "esp32_online": self.esp32_connected,
                "esp32_rssi_dbm": self.esp32_rssi,
                "esp32_watchdog_state": self.esp32_watchdog_state,
                "last_heartbeat_age_s": hb_age_s,
                "heartbeat_count": self.heartbeat_count,
                "commands_sent": self.commands_sent_count,
                "acks_received": self.acks_received_count,
                "ack_timeouts": self.ack_timeout_count,
                "pending_ack_count": len(self._pending_commands),
                "latest_rtt_ms": self.latest_rtt_ms,
                "avg_rtt_ms": avg_rtt,
                "last_command_id": self.last_command_id,
            }

    def get_comm_events(self, limit: int = 30) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self.comm_events[-limit:])

    def publish_live_phase(
        self,
        phase_cmd: str,
        signal_mode: str = "paired_corridor",
        approach_states: Optional[Dict[str, str]] = None,
        duration: int = 30,
        decision_id: str = "DEC-LIVE-001",
        force: bool = False,
    ) -> Optional[str]:
        """
        Publishes ONE authoritative command JSON to `traffic/signals/control` with unique `command_id`.
        Deduplicates steady-state repeats and issues non-blocking keepalives every `keepalive_interval_s`
        to feed the ESP32 communication-loss watchdog without double-publishing across topics.
        """
        norm_phase = normalize_phase_cmd(phase_cmd)
        now_epoch = time.time()
        approaches = approach_states or {
            "north": "RED",
            "south": "RED",
            "east": "RED",
            "west": "RED",
        }

        with self._lock:
            is_transition = norm_phase != self._current_phase
            is_keepalive = (now_epoch - self._last_phase_publish_time) >= self.keepalive_interval_s
            if not force and not is_transition and not is_keepalive:
                return None

            self._current_phase = norm_phase
            self._last_phase_publish_time = now_epoch

        command_id = self._next_command_id()
        issued_iso = datetime.now().isoformat()
        control_payload = {
            "event": "PHASE_COMMAND" if is_transition or force else "PHASE_KEEPALIVE",
            "command_id": command_id,
            "decision_id": decision_id,
            "phase": norm_phase,
            "signal_mode": signal_mode,
            "duration_sec": int(duration),
            "north": approaches.get("north", "RED"),
            "south": approaches.get("south", "RED"),
            "east": approaches.get("east", "RED"),
            "west": approaches.get("west", "RED"),
            "expected_gpio": build_expected_gpio(approaches),
            "issued_at": issued_iso,
        }

        with self._lock:
            self.last_command_id = command_id
            self.last_publish_time = datetime.now().strftime("%H:%M:%S")
            self.latest_control_payload = {**control_payload, "approach_states": dict(approaches)}

        if self.connected and self.client:
            try:
                sent_perf = time.perf_counter()
                with self._lock:
                    self._pending_commands[command_id] = {
                        "command_id": command_id,
                        "decision_id": decision_id,
                        "expected_phase": norm_phase,
                        "approach_states": dict(approaches),
                        "sent_perf": sent_perf,
                    }
                    self.commands_sent_count += 1
                self.client.publish(TOPIC_CONTROL, json.dumps(control_payload), qos=1)
                self._record_comm_event(
                    "COMMAND_PUBLISHED",
                    {
                        "command_id": command_id,
                        "topic": TOPIC_CONTROL,
                        "phase": norm_phase,
                        "is_transition": is_transition,
                    },
                )
                if is_transition:
                    logger.info(
                        f"[MQTT CONTROL] Published {command_id} -> [{norm_phase}] (dur={duration}s, topic={TOPIC_CONTROL})"
                    )
                return command_id
            except Exception as e:
                with self._lock:
                    self._pending_commands.pop(command_id, None)
                logger.warning(f"MQTT publish_live_phase failed: {e}")
                return None

        logger.info(
            f"[MQTT SIMULATOR] Broker disconnected; skipped live hardware publish for {command_id} [{norm_phase}]"
        )
        return None

    def publish_decision_plan(self, decision: Dict[str, Any]) -> None:
        """Publishes Supervisor decision audit telemetry to `traffic/system/decisions` without faking ACKs."""
        self.latest_decision_published = decision
        self.last_publish_time = datetime.now().strftime("%H:%M:%S")

        payload = {
            "event": "SUPERVISOR_DECISION",
            "decision_id": decision.get("decision_id"),
            "action": decision.get("action"),
            "target_approach": decision.get("target_approach"),
            "duration_seconds": decision.get("duration_seconds", 30),
            "prev_green_time": decision.get("prev_green_time", 30),
            "durations": decision.get("plan", {}).get("phase_durations", {}),
            "status": decision.get("supervisor_status"),
            "timestamp": datetime.now().isoformat(),
        }

        if self.connected and self.client:
            try:
                self.client.publish(TOPIC_DECISIONS, json.dumps(payload), qos=0)
                logger.info(
                    f"Published decision plan {decision.get('decision_id')} to MQTT topic {TOPIC_DECISIONS}"
                )
            except Exception as e:
                logger.warning(f"MQTT decision publish failed: {e}")
        else:
            logger.info(
                f"[MQTT SIMULATOR] Dispatched decision plan {decision.get('decision_id')} to topic {TOPIC_DECISIONS}"
            )

    def publish_manual_override(self, direction: str, state: str, duration: int) -> Dict[str, Any]:
        """Publishes a single authoritative manual override command to `traffic/signals/control`."""
        dir_low = direction.strip().lower()
        st_up = state.strip().upper()

        if st_up == "ALL_RED" or "all" in dir_low:
            phase_cmd = "ALL_RED"
            approaches = {"north": "RED", "south": "RED", "east": "RED", "west": "RED"}
        elif "north" in dir_low or "south" in dir_low:
            phase_cmd = "NS_YELLOW" if st_up == "YELLOW" else ("ALL_RED" if st_up == "RED" else "NS_GREEN")
            col = st_up if st_up in ("GREEN", "YELLOW", "RED") else "GREEN"
            approaches = {"north": col, "south": col, "east": "RED", "west": "RED"}
        else:
            phase_cmd = "EW_YELLOW" if st_up == "YELLOW" else ("ALL_RED" if st_up == "RED" else "EW_GREEN")
            col = st_up if st_up in ("GREEN", "YELLOW", "RED") else "GREEN"
            approaches = {"north": "RED", "south": "RED", "east": col, "west": col}

        decision_id = f"DEC-OVERRIDE-{int(time.time())}"
        cmd_id = self.publish_live_phase(
            phase_cmd=phase_cmd,
            signal_mode="paired_corridor",
            approach_states=approaches,
            duration=duration,
            decision_id=decision_id,
            force=True,
        )

        return {
            "event": "MANUAL_TEST_OVERRIDE",
            "command_id": cmd_id,
            "decision_id": decision_id,
            "phase": phase_cmd,
            "direction": direction,
            "state": state,
            "duration_sec": duration,
            "dispatched_to_broker": cmd_id is not None,
            "timestamp": datetime.now().isoformat(),
        }


mqtt_client = HardwareMQTTClient()
