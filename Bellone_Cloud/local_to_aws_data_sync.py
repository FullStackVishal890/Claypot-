"""bellone_cloud/local_to_aws_data_sync.py

Bellone local-to-cloud fallback synchronization.
"""
import logging

import database

logger = logging.getLogger(__name__)


def sync_records():
    """Sync all configured local fallback tables to the configured cloud database."""
    pump_synced = database.transfer_and_delete_data()
    diesel_synced = False

    if not database.config.LOCAL_DATABASE["enabled"]:
        logger.info("Local database sync is disabled")
        return pump_synced

    if not database._validate_cloud_config():
        return False

    local_connection = cloud_connection = None
    local_cursor = cloud_cursor = None
    cloud_committed = False
    try:
        local_connection = database.connect_with_retry(database.get_local_params())
        local_cursor = local_connection.cursor()
        local_cursor.execute(
            f"SELECT fuelLevel, dt, tm, dttm FROM {database._table(database.config.TABLES['local_diesel'])}"
        )
        rows = local_cursor.fetchall()
        if not rows:
            return pump_synced

        cloud_connection = database.connect_with_retry(database.get_cloud_params())
        cloud_cursor = cloud_connection.cursor()
        cloud_cursor.executemany(
            f"INSERT INTO {database._table(database.config.TABLES['diesel'])} "
            "(fuelLevel, dt, tm, dttm) VALUES (%s, %s, %s, %s)",
            rows,
        )
        cloud_connection.commit()
        cloud_committed = True
        local_cursor.execute(
            f"DELETE FROM {database._table(database.config.TABLES['local_diesel'])}"
        )
        local_connection.commit()
        diesel_synced = True
        logger.info("Transferred %s diesel rows", len(rows))
    except Exception as exc:
        logger.error("Diesel sync failed: %s", exc)
        if cloud_committed:
            logger.error("Cloud diesel rows were committed before local cleanup failed; a retry may duplicate them")
        for connection, label in (
            (cloud_connection, "cloud"),
            (local_connection, "local"),
        ):
            if connection is not None:
                try:
                    connection.rollback()
                except Exception as rollback_exc:
                    logger.warning("%s diesel-sync rollback failed: %s", label, rollback_exc)
    finally:
        database._close(local_cursor, local_connection)
        database._close(cloud_cursor, cloud_connection)
    return pump_synced or diesel_synced
