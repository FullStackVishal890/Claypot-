import json
import logging
import os
import signal
import threading
import time
from datetime import datetime

try:
    import pyads
except Exception:
    pyads = None

import database as db
import gvl
import mqtt_service as mqtt
import plc

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("bellone")

running = True


def stop_app(signum, frame):
    global running
    logger.info("Shutdown requested")
    running = False


signal.signal(signal.SIGINT, stop_app)
signal.signal(signal.SIGTERM, stop_app)


def read_items():
    output_items = []
    flat_payload = {}

    for controller in gvl.parameter_list[0]["controllers"]:
        connection = plc.get_connection(controller["controller_net_id"])
        if connection is None:
            continue

        for item in controller["items"]:
            mqtt_item = {
                "item_id": item["id"],
                "item_name": item["name"],
                "parameters": {},
            }
            db_item = {"id": item["id"], "name": item["name"]}

            for parameter in item["parameters"]:
                try:
                    value = connection.read_by_name(
                        "GVL." + parameter["PLCVariableName"],
                        parameter["PLCVariableDataType"],
                    )
                    mqtt_name = parameter["MQTTVariableName"]
                    mqtt_item["parameters"][mqtt_name] = value
                    flat_payload[mqtt_name] = value
                    if "columnName" in parameter:
                        db_item[parameter["columnName"]] = value
                except Exception as exc:
                    logger.warning(
                        "Cannot read %s from PLC %s: %s",
                        parameter["PLCVariableName"],
                        controller["controller_net_id"],
                        exc,
                    )
            output_items.append(mqtt_item)
            db_item["_db_payload"] = True
            yield db_item


def publish_requested_data(output_items):
    payload = {
        "device_type": gvl.parameter_list[0]["device_type"],
        "items": output_items,
    }
    mqtt.publish(gvl.parameter_list[0]["mqtt_topic"], json.dumps(payload))


def data_retrieval_repeater():
    last_db_minute = None
    previous_status = {}

    while running:
        now = datetime.now()
        output_items = []
        db_records = []

        for db_item in read_items():
            output_items.append({
                "item_id": db_item["id"],
                "item_name": db_item["name"],
                "parameters": {
                    key: value for key, value in db_item.items()
                    if key not in ("id", "name", "_db_payload")
                },
            })
            db_records.append(db_item)

        if gvl.sendMqttData:
            publish_requested_data(output_items)
            gvl.sendMqttData = False

        minute_bucket = (now.year, now.month, now.day, now.hour, now.minute // 10)
        if now.minute % 10 == 0 and minute_bucket != last_db_minute:
            db.transfer_and_delete_data()
            for record in db_records:
                if record["id"] == "dieselPumpFuel" or "fuelLevel" in record:
                    fuel_level = record.get("fuelLevel")
                    if fuel_level is not None:
                        db.insert_diesel_fuel_level(round(float(fuel_level), 2))
                else:
                    db.insert_record(record)
            last_db_minute = minute_bucket

        time.sleep(2)


def main():
    mqtt.connect()
    plc.start_availability_monitor()
    worker = threading.Thread(
        target=data_retrieval_repeater,
        name="bellone-data-loop",
        daemon=True,
    )
    worker.start()
    worker.join()


if __name__ == "__main__":
    main()
