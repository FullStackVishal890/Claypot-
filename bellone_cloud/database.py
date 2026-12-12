import logging
import time
from datetime import datetime, timezone
from typing import Iterable, Optional

try:
    import mysql.connector as mysql_connector
    from mysql.connector import Error
except (ImportError, OSError):
    mysql_connector = None
    Error = Exception

import gvl

LOGGER = logging.getLogger(__name__)


def _connect(params: dict, retries: int = 3, delay: float = 2.0):
    if mysql_connector is None:
        LOGGER.warning("MySQL connector is unavailable")
        return None
    for attempt in range(1, retries + 1):
        try:
            return mysql_connector.connect(**params)
        except Error as exc:
            LOGGER.warning("Database connection attempt %d/%d failed: %s", attempt, retries, exc)
            if attempt < retries:
                time.sleep(delay)
                delay *= 2
    return None


def insert_record(data: dict) -> bool:
    if not data:
        return False
    cloud = _connect(gvl.cloud_db)
    if cloud:
        try:
            cursor = cloud.cursor()
            timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
            sql = (
                f"INSERT INTO {gvl.cloud_table} "
                "(pump_id, pump_name, run_status, trip_status, dt, DP_status, actual_status) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)"
            )
            if 'run_status' in data:
                values = (
                    data['id'], data['name'], data.get('run_status'),
                    data.get('trip_status'), timestamp, data.get('DP_status'),
                    data.get('actual_status')
                )
            else:
                parameters = data.get('parameters', {})
                values = (
                    data['item_id'], data['item_name'],
                    parameters.get('RunStatus'), parameters.get('TripStatus'),
                    timestamp, parameters.get('DPStatus'), parameters.get('ActualStatus')
                )
            cursor.execute(sql, values)
            cloud.commit()
            return True
        except Error:
            LOGGER.exception("Cloud pump insert failed")
            cloud.rollback()
        finally:
            if 'cursor' in locals():
                cursor.close()
            cloud.close()

    local = _connect(gvl.local_db)
    if not local:
        LOGGER.error("Cloud and local database inserts both failed")
        return False
    try:
        cursor = local.cursor()
        timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        sql = (
            f"INSERT INTO {gvl.local_table} "
            "(pump_id, pump_name, run_status, trip_status, dt, DP_status, actual_status) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)"
        )
        if 'run_status' in data:
            values = (
                data['id'], data['name'], data.get('run_status'),
                data.get('trip_status'), timestamp, data.get('DP_status'),
                data.get('actual_status')
            )
        else:
            parameters = data.get('parameters', {})
            values = (
                data['item_id'], data['item_name'],
                parameters.get('RunStatus'), parameters.get('TripStatus'),
                timestamp, parameters.get('DPStatus'), parameters.get('ActualStatus')
            )
        cursor.execute(sql, values)
        local.commit()
        return True
    except Error:
        LOGGER.exception("Local pump insert failed")
        local.rollback()
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        local.close()


def insert_pump_trip_alert(message: str, level: int) -> Optional[int]:
    connection = _connect(gvl.cloud_db)
    if not connection:
        LOGGER.error("Unable to insert alert: cloud database unavailable")
        return None
    try:
        cursor = connection.cursor()
        timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        sql = f"INSERT INTO {gvl.alerts_table} (dt, type, message, ack) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (timestamp, level, message, 0))
        connection.commit()
        return cursor.lastrowid
    except Error:
        LOGGER.exception("Alert insert failed")
        connection.rollback()
        return None
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()


def insert_blu_ticket_record(alert_id: int, blu_ticket_id) -> bool:
    connection = _connect(gvl.cloud_db)
    if not connection:
        return False
    try:
        cursor = connection.cursor()
        sql = f"INSERT INTO {gvl.blu_ticket_table} (alert_id, blu_id, resolved) VALUES (%s, %s, %s)"
        cursor.execute(sql, (alert_id, blu_ticket_id, 0))
        connection.commit()
        return True
    except Error:
        LOGGER.exception("Blu ticket record insert failed")
        connection.rollback()
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()


def insert_diesel_fuel_level(fuel_level: float) -> bool:
    connection = _connect(gvl.cloud_db)
    if not connection:
        return local_insert_diesel_fuel_level(fuel_level)
    try:
        cursor = connection.cursor()
        now = datetime.now(timezone.utc)
        sql = (
            f"INSERT INTO {gvl.diesel_cloud_table} "
            "(fuelLevel, dt, tm, dttm) VALUES (%s, %s, %s, %s)"
        )
        cursor.execute(sql, (
            round(float(fuel_level), 2),
            now.strftime('%Y-%m-%d'),
            now.strftime('%H:%M:%S'),
            now.strftime('%Y-%m-%d %H:%M:%S')
        ))
        connection.commit()
        return True
    except Error:
        LOGGER.exception("Diesel fuel insert failed")
        connection.rollback()
        return local_insert_diesel_fuel_level(fuel_level)
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()


def local_insert_diesel_fuel_level(fuel_level: float) -> bool:
    connection = _connect(gvl.local_db)
    if not connection:
        return False
    try:
        cursor = connection.cursor()
        now = datetime.now(timezone.utc)
        sql = (
            f"INSERT INTO {gvl.diesel_local_table} "
            "(fuelLevel, dt, tm, dttm) VALUES (%s, %s, %s, %s)"
        )
        cursor.execute(sql, (
            round(float(fuel_level), 2),
            now.strftime('%Y-%m-%d'),
            now.strftime('%H:%M:%S'),
            now.strftime('%Y-%m-%d %H:%M:%S')
        ))
        connection.commit()
        return True
    except Error:
        LOGGER.exception("Local diesel fuel insert failed")
        connection.rollback()
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()


def _fetch_and_transfer(local_table: str, cloud_table: str, columns: Iterable[str]) -> bool:
    local = _connect(gvl.local_db)
    cloud = _connect(gvl.cloud_db)
    if not local or not cloud:
        if local:
            local.close()
        if cloud:
            cloud.close()
        LOGGER.warning("Sync skipped: local or cloud database unavailable")
        return False

    local_cursor = cloud_cursor = None
    try:
        local_cursor = local.cursor(dictionary=True)
        local_cursor.execute(f"SELECT * FROM {local_table}")
        rows = local_cursor.fetchall()
        if not rows:
            return True

        column_names = list(columns)
        placeholders = ', '.join(['%s'] * len(column_names))
        columns_sql = ', '.join(column_names)
        values = [tuple(row[name] for name in column_names) for row in rows]

        cloud_cursor = cloud.cursor()
        cloud_cursor.executemany(
            f"INSERT INTO {cloud_table} ({columns_sql}) VALUES ({placeholders})",
            values
        )
        cloud.commit()

        local_cursor.execute(f"DELETE FROM {local_table}")
        local.commit()
        LOGGER.info("Transferred %d records from %s to %s", len(rows), local_table, cloud_table)
        return True
    except Error:
        LOGGER.exception("Data transfer failed")
        cloud.rollback()
        local.rollback()
        return False
    finally:
        if local_cursor:
            local_cursor.close()
        if cloud_cursor:
            cloud_cursor.close()
        local.close()
        cloud.close()


def transfer_and_delete_data() -> bool:
    return _fetch_and_transfer(
        gvl.local_table,
        gvl.cloud_table,
        ('pump_id', 'pump_name', 'run_status', 'trip_status', 'dt', 'DP_status', 'actual_status')
    )


def transfer_diesel_data() -> bool:
    return _fetch_and_transfer(
        gvl.diesel_local_table,
        gvl.diesel_cloud_table,
        ('fuelLevel', 'dt', 'tm', 'dttm')
    )
