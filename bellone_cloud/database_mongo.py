import logging
import os
from datetime import datetime, timezone

import pymongo

LOGGER = logging.getLogger(__name__)


def _collection():
    uri = os.getenv('BELLONE_MONGO_URI', '')
    if not uri:
        LOGGER.warning("Bellone MongoDB URI is not configured")
        return None
    database_name = os.getenv('BELLONE_MONGO_DATABASE', 'octopus')
    collection_name = os.getenv(
        'BELLONE_MONGO_COLLECTION',
        'octopus-server-room-monitoring-log'
    )
    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        return client, client[database_name][collection_name]
    except Exception:
        LOGGER.exception("MongoDB connection failed")
        return None


def insert_param_record(device_id, device_name, param_id, param_name, value,
                        setpoint_low, setpoint_high, is_alarm):
    result = _collection()
    if not result:
        return False
    client, collection = result
    try:
        now = datetime.now(timezone.utc)
        document = {
            'device_id': device_id,
            'device_name': device_name,
            'param_id': param_id,
            'param_name': param_name,
            'value': value,
            'dt': now.strftime('%Y-%m-%d %H:%M:%S'),
            'setpoint_low': setpoint_low,
            'setpoint_high': setpoint_high,
            'isAlarm': is_alarm,
        }
        collection.insert_one(document)
        return True
    except Exception:
        LOGGER.exception("MongoDB insert failed")
        return False
    finally:
        client.close()


def get_all_records():
    result = _collection()
    if not result:
        return []
    client, collection = result
    try:
        return list(collection.find())
    finally:
        client.close()


def delete_record_by_id(record_id):
    result = _collection()
    if not result:
        return False
    client, collection = result
    try:
        result = collection.delete_one({'_id': record_id})
        return result.deleted_count == 1
    finally:
        client.close()
