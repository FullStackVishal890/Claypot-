import logging

import database

LOGGER = logging.getLogger(__name__)


def sync_records():
    # Pump and diesel transfers are transaction-safe at the database layer:
    # cloud commit succeeds before local rows are removed.
    pump_ok = database.transfer_and_delete_data()
    diesel_ok = database.transfer_diesel_data()
    LOGGER.info("Sync complete: pumps=%s diesel=%s", pump_ok, diesel_ok)
    return pump_ok and diesel_ok
