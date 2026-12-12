"""bellone_cloud/database_mongo.py

Optional MongoDB support.

This module is disabled unless MONGO_URI is explicitly configured.
"""
import logging
from datetime import datetime

import pymongo

import config

logger = logging.getLogger(__name__)


def _client():
    uri = config.MONGO["uri"]
    if not uri:
        logger.warning("MONGO_URI is not configured")
        return None
    try:
        return pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000)
    except Exception as exc:
        logger.error("MongoDB connection failed: %s", exc)
        return None


def insert_param_record(device_id, device_name, param_id, param_name, value,
                        setpoint_low, setpoint_high, is_alarm):
    database_name = config.MONGO["database"]
    collection_name = config.MONGO["collection"]
    if not database_name or not collection_name:
        logger.warning("MONGO_DATABASE or MONGO_COLLECTION is not configured")
        return None
    client = _client()
    if client is None:
        return None
    document = {
        "device_id": device_id,
        "device_name": device_name,
        "param_id": param_id,
        "param_name": param_name,
        "value": value,
        "dt": datetime.now().isoformat(),
        "setpoint_low": setpoint_low,
        "setpoint_high": setpoint_high,
        "isAlarm": is_alarm,
    }
    try:
        return client[database_name][collection_name].insert_one(document).inserted_id
    except Exception as exc:
        logger.error("MongoDB insert failed: %s", exc)
        return None
    finally:
        try:
            client.close()
        except Exception as exc:
            logger.warning("Failed to close MongoDB client: %s", exc)
