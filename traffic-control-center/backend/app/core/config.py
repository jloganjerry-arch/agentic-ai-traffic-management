import os

_DEFAULT_INDIAN_SUMOCFG = os.path.normpath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
        "..",
        "indian_traffic_simulation",
        "configs",
        "four_lane_normal_urban.sumocfg",
    )
)
_LEGACY_SEM5_SUMOCFG = r"C:\Traffic Project\config\junction_4way_sem5.sumocfg"


class Settings:
    PROJECT_NAME: str = "Traffic Control Center Backend"
    API_V1_STR: str = "/api/v1"
    WS_PATH: str = "/ws/live"
    DATA_SOURCE_TYPE: str = os.getenv("DATA_SOURCE_TYPE", "sumo")  # 'sumo' or 'camera'
    SUMO_CONFIG_PATH: str = os.getenv(
        "SUMO_CONFIG_PATH",
        _DEFAULT_INDIAN_SUMOCFG if os.path.exists(_DEFAULT_INDIAN_SUMOCFG) else _LEGACY_SEM5_SUMOCFG,
    )
    SUMO_SEED: int = int(os.getenv("SUMO_SEED", "42"))
    SUMO_SCENARIO_ID: str = os.getenv("SUMO_SCENARIO_ID", "baseline_balanced")
    SUMO_SIMULATION_SPEED: float = float(os.getenv("SUMO_SIMULATION_SPEED", "1.0"))
    MQTT_BROKER_HOST: str = os.getenv("MQTT_BROKER_HOST", "localhost")
    MQTT_BROKER_PORT: int = int(os.getenv("MQTT_BROKER_PORT", "1883"))
    MQTT_TOPIC: str = os.getenv("MQTT_TOPIC", "traffic/signals")
    # Two-stage Safety Agent rollout: "shadow" (Stage A audit-only) -> "enforced" (Stage B hard gate)
    SAFETY_ENFORCEMENT_MODE: str = os.getenv("SAFETY_ENFORCEMENT_MODE", "enforced")


settings = Settings()
