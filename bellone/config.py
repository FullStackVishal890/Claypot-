"""Centralized Bellone-only configuration.

MQTT topics, table names, and database settings are defined here.
Secrets and infrastructure overrides are read from environment variables.
"""
import os


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


MQTT_TOPICS = {
    "data": os.getenv("BELLONE_MQTT_DATA_TOPIC", "bellonapumps"),
    "request": os.getenv("BELLONE_MQTT_REQUEST_TOPIC", "bellonapumps-ask"),
    "alerts": os.getenv("BELLONE_MQTT_ALERT_TOPIC", "bellona_alerts"),
}

TABLES = {
    "pump": os.getenv("BELLONE_TABLE_PUMP", "bellona_water_pumps"),
    "blu_ticket": os.getenv("BELLONE_TABLE_BLU_TICKET", "bellona_blu_app_ticket_record"),
    "alert": os.getenv("BELLONE_TABLE_ALERT", "bellona_alerts"),
    "diesel": os.getenv("BELLONE_TABLE_DIESEL", "bellona_DieselPump_storage"),
    "electric_meter": os.getenv("BELLONE_TABLE_ELECTRIC_METER", "quantum_electric_meters"),
    "local_pump": os.getenv("BELLONE_LOCAL_TABLE_PUMP", "local_bellona_water_pumps"),
    "local_diesel": os.getenv("BELLONE_LOCAL_TABLE_DIESEL", "local_bellona_DieselPump_storage"),
}

DATABASE = {
    "host": os.getenv("DB_HOST", ""),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", ""),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "bellona_db"),
    "connect_timeout": int(os.getenv("DB_CONNECT_TIMEOUT", "10")),
    "charset": "utf8mb4",
}

LOCAL_DATABASE = {
    "enabled": _env_bool("LOCAL_DB_ENABLED", False),
    "host": os.getenv("LOCAL_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("LOCAL_DB_PORT", "3306")),
    "user": os.getenv("LOCAL_DB_USER", ""),
    "password": os.getenv("LOCAL_DB_PASSWORD", ""),
    "database": os.getenv("LOCAL_DB_NAME", ""),
    "connect_timeout": int(os.getenv("LOCAL_DB_CONNECT_TIMEOUT", "5")),
}
