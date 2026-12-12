"""bellone_cloud/database.py

Bellone MySQL operations with environment-driven connection settings,
bounded retries, local fallback, and safe resource cleanup.
"""
import logging
import re
import time
from datetime import datetime
from typing import Optional

import mysql.connector
from mysql.connector import Error

import config

logger = logging.getLogger(__name__)
_SAFE_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _table(name: str) -> str:
    if not _SAFE_IDENTIFIER.fullmatch(name):
        raise ValueError("Invalid database table name")
    return name


def connect_with_retry(params: dict, max_retries: int = 3, wait_time: float = 2.0):
    last_error = None
    for attempt in range(1, max_retries + 1):
        connection = None
        connected = False
        try:
            connection = mysql.connector.connect(**params)
            connected = connection.is_connected()
            if connected:
                return connection
            last_error = RuntimeError("Database connector returned a disconnected connection")
            logger.warning("DB connection attempt %s/%s returned a disconnected connection",
                           attempt, max_retries)
        except Error as exc:
            last_error = exc
            logger.warning("DB connection attempt %s/%s failed: %s", attempt, max_retries, exc)
        except Exception as exc:
            last_error = exc
            logger.warning("DB connection attempt %s/%s failed unexpectedly: %s", attempt, max_retries, exc)
        finally:
            if connection is not None and not connected:
                try:
                    connection.close()
                except Exception as exc:
                    logger.warning("Failed to close unsuccessful DB connection: %s", exc)
        if attempt < max_retries:
            time.sleep(wait_time)
            wait_time = min(wait_time * 2, 30)
    raise RuntimeError("Could not establish database connection") from last_error


def get_cloud_params() -> dict:
    return {
        "host": config.DATABASE["host"],
        "port": config.DATABASE["port"],
        "user": config.DATABASE["user"],
        "password": config.DATABASE["password"],
        "database": config.DATABASE["database"],
        "connect_timeout": config.DATABASE["connect_timeout"],
        "charset": config.DATABASE["charset"],
        "autocommit": False,
    }


def get_local_params() -> dict:
    return {
        "host": config.LOCAL_DATABASE["host"],
        "port": config.LOCAL_DATABASE["port"],
        "user": config.LOCAL_DATABASE["user"],
        "password": config.LOCAL_DATABASE["password"],
        "database": config.LOCAL_DATABASE["database"],
        "connect_timeout": config.LOCAL_DATABASE["connect_timeout"],
        "charset": "utf8mb4",
        "autocommit": False,
    }


def _close(cursor, connection) -> None:
    if cursor is not None:
        try:
            cursor.close()
        except Exception as exc:
            logger.warning("Failed to close DB cursor: %s", exc)
    if connection is not None:
        try:
            connection.close()
        except Exception as exc:
            logger.warning("Failed to close DB connection: %s", exc)


def _validate_cloud_config() -> bool:
    missing = [key for key in ("host", "user", "password", "database") if not config.DATABASE[key]]
    if missing:
        logger.warning("Cloud database is not configured; missing: %s", ", ".join(missing))
        return False
    return True


def insert_record(data: dict) -> bool:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    parameters = data.get("parameters") or {}
    pump_id = data.get("id", data.get("item_id"))
    pump_name = data.get("name", data.get("item_name"))
    run_status = data.get("run_status", parameters.get("RunStatus"))
    trip_status = data.get("trip_status", parameters.get("TripStatus"))
    dp_status = data.get("DP_status", parameters.get("DPStatus"))
    actual_status = data.get("actual_status", parameters.get("ActualStatus"))
    values = (pump_id, pump_name, run_status, trip_status, timestamp, dp_status, actual_status)

    sql = (
        f"INSERT INTO {_table(config.TABLES['pump'])} "
        "(pump_id, pump_name, run_status, trip_status, dt, DP_status, actual_status) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)"
    )

    if _validate_cloud_config():
        connection = cursor = None
        try:
            connection = connect_with_retry(get_cloud_params())
            cursor = connection.cursor()
            cursor.execute(sql, values)
            connection.commit()
            logger.info("Bellone pump record inserted")
            return True
        except Exception as exc:
            logger.error("Cloud pump insert failed: %s", exc)
        finally:
            _close(cursor, connection)

    return local_insert_record(values)


def local_insert_record(values: tuple) -> bool:
    if not config.LOCAL_DATABASE["enabled"]:
        logger.info("Local DB fallback is disabled; record not persisted")
        return False
    if not config.LOCAL_DATABASE["database"] or not config.LOCAL_DATABASE["user"]:
        logger.warning("Local DB fallback is enabled but incomplete")
        return False

    connection = cursor = None
    try:
        connection = connect_with_retry(get_local_params())
        cursor = connection.cursor()
        sql = (
            f"INSERT INTO {_table(config.TABLES['local_pump'])} "
            "(pump_id, pump_name, run_status, trip_status, dt, DP_status, actual_status) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)"
        )
        cursor.execute(sql, values)
        connection.commit()
        logger.info("Pump record stored in the local fallback DB")
        return True
    except Exception as exc:
        logger.error("Local pump insert failed: %s", exc)
        return False
    finally:
        _close(cursor, connection)


def insert_pump_trip_alert(message: str, level: int) -> Optional[int]:
    if not _validate_cloud_config():
        return None
    connection = cursor = None
    try:
        connection = connect_with_retry(get_cloud_params())
        cursor = connection.cursor()
        sql = (
            f"INSERT INTO {_table(config.TABLES['alert'])} (dt, type, message, ack) "
            "VALUES (%s, %s, %s, %s)"
        )
        cursor.execute(sql, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), level, message, 0))
        connection.commit()
        return cursor.lastrowid
    except Exception as exc:
        logger.error("Alert insert failed: %s", exc)
        return None
    finally:
        _close(cursor, connection)


def insert_blu_ticket_record(alert_id: int, blu_ticket_id) -> bool:
    if not _validate_cloud_config():
        return False
    connection = cursor = None
    try:
        connection = connect_with_retry(get_cloud_params())
        cursor = connection.cursor()
        sql = (
            f"INSERT INTO {_table(config.TABLES['blu_ticket'])} (alert_id, blu_id, resolved) "
            "VALUES (%s, %s, %s)"
        )
        cursor.execute(sql, (alert_id, blu_ticket_id, 0))
        connection.commit()
        return True
    except Exception as exc:
        logger.error("Blu ticket insert failed: %s", exc)
        return False
    finally:
        _close(cursor, connection)


def insert_diesel_fuel_level(fuel_level: float) -> bool:
    now = datetime.now()
    values = (
        fuel_level,
        now.strftime("%Y-%m-%d"),
        now.strftime("%H:%M:%S"),
        now.strftime("%Y-%m-%d %H:%M:%S"),
    )
    if _validate_cloud_config():
        connection = cursor = None
        try:
            connection = connect_with_retry(get_cloud_params())
            cursor = connection.cursor()
            sql = (
                f"INSERT INTO {_table(config.TABLES['diesel'])} (fuelLevel, dt, tm, dttm) "
                "VALUES (%s, %s, %s, %s)"
            )
            cursor.execute(sql, values)
            connection.commit()
            return True
        except Exception as exc:
            logger.error("Diesel fuel insert failed: %s", exc)
        finally:
            _close(cursor, connection)

    if not config.LOCAL_DATABASE["enabled"]:
        return False
    connection = cursor = None
    try:
        connection = connect_with_retry(get_local_params())
        cursor = connection.cursor()
        sql = (
            f"INSERT INTO {_table(config.TABLES['local_diesel'])} (fuelLevel, dt, tm, dttm) "
            "VALUES (%s, %s, %s, %s)"
        )
        cursor.execute(sql, values)
        connection.commit()
        return True
    except Exception as exc:
        logger.error("Local diesel fuel insert failed: %s", exc)
        return False
    finally:
        _close(cursor, connection)


def get_previous_em_records() -> list:
    readings = [0, 0, 0]
    if not _validate_cloud_config():
        return readings
    connection = cursor = None
    try:
        connection = connect_with_retry(get_cloud_params())
        cursor = connection.cursor()
        for index, meter in enumerate(("em5", "em6", "em8")):
            sql = (
                f"SELECT kwh FROM {_table(config.TABLES['electric_meter'])} "
                "WHERE meter_id = %s AND kwh > 0 ORDER BY id DESC LIMIT 1"
            )
            cursor.execute(sql, (meter,))
            row = cursor.fetchone()
            readings[index] = row[0] if row else 0
    except Exception as exc:
        logger.error("Failed to retrieve energy meter records: %s", exc)
    finally:
        _close(cursor, connection)
    return readings


def transfer_and_delete_data() -> bool:
    if not config.LOCAL_DATABASE["enabled"]:
        return False
    if not _validate_cloud_config():
        return False

    local_connection = cloud_connection = None
    local_cursor = cloud_cursor = None
    cloud_committed = False
    try:
        local_connection = connect_with_retry(get_local_params())
        local_cursor = local_connection.cursor()
        local_cursor.execute(f"SELECT * FROM {_table(config.TABLES['local_pump'])}")
        rows = local_cursor.fetchall()
        if not rows:
            return True

        column_names = []
        for description in local_cursor.description:
            name = description[0]
            if name.lower() == "id":
                continue
            if not _SAFE_IDENTIFIER.fullmatch(name):
                raise ValueError("Invalid database column name")
            column_names.append(name)
        filtered_rows = [
            tuple(row[index] for index, description in enumerate(local_cursor.description)
                  if description[0].lower() != "id")
            for row in rows
        ]
        placeholders = ", ".join(["%s"] * len(column_names))
        columns = ", ".join(column_names)

        cloud_connection = connect_with_retry(get_cloud_params())
        cloud_cursor = cloud_connection.cursor()
        cloud_cursor.executemany(
            f"INSERT INTO {_table(config.TABLES['pump'])} ({columns}) VALUES ({placeholders})",
            filtered_rows,
        )
        cloud_connection.commit()
        cloud_committed = True
        local_cursor.execute(f"DELETE FROM {_table(config.TABLES['local_pump'])}")
        local_connection.commit()
        logger.info("Transferred %s Bellone pump rows", len(filtered_rows))
        return True
    except Exception as exc:
        logger.error("Local-to-cloud pump transfer failed: %s", exc)
        if cloud_committed:
            logger.error("Cloud rows were committed before local cleanup failed; a retry may duplicate them")
        if cloud_connection:
            try:
                cloud_connection.rollback()
            except Exception as rollback_exc:
                logger.warning("Cloud pump-transfer rollback failed: %s", rollback_exc)
        if local_connection:
            try:
                local_connection.rollback()
            except Exception as rollback_exc:
                logger.warning("Local pump-transfer rollback failed: %s", rollback_exc)
        return False
    finally:
        _close(local_cursor, local_connection)
        _close(cloud_cursor, cloud_connection)
