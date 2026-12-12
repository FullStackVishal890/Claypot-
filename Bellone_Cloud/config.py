"""bellone_cloud/config.py

Centralized Bellone-only configuration.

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

PLC = {
    "enabled": _env_bool("PLC_ENABLED", True),
}

MQTT = {
    "host": os.getenv("MQTT_BROKER_HOST", ""),
    "port": int(os.getenv("MQTT_PORT", "8883")),
    "username": os.getenv("MQTT_USERNAME", ""),
    "password": os.getenv("MQTT_PASSWORD", ""),
    "tls": _env_bool("MQTT_TLS", True),
}

EMAIL = {
    "url": os.getenv("EMAIL_SERVICE_URL", ""),
    "username": os.getenv("EMAIL_USERNAME", ""),
    "password": os.getenv("EMAIL_PASSWORD", ""),
}

BLU_APP = {
    "url": os.getenv("BLU_APP_URL", ""),
    "authkey": os.getenv("BLU_APP_AUTHKEY", ""),
    "building": os.getenv("BLU_APP_BUILDING", "Bellona"),
    "name": os.getenv("BLU_APP_NAME", "Bellona"),
    "email": os.getenv("BLU_APP_EMAIL", ""),
    "domestic_category_id": int(os.getenv("BLU_DOMESTIC_CATEGORY_ID", "291")),
    "flush_category_id": int(os.getenv("BLU_FLUSH_CATEGORY_ID", "292")),
}

HTTP = {
    "timeout_seconds": float(os.getenv("HTTP_TIMEOUT_SECONDS", "10")),
    "param_data_url": os.getenv("PARAM_DATA_URL", ""),
}

MONGO = {
    "uri": os.getenv("MONGO_URI", ""),
    "database": os.getenv("MONGO_DATABASE", ""),
    "collection": os.getenv("MONGO_COLLECTION", ""),
}

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
