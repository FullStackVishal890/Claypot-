"""bellone_cloud/main.py

Bellone main process: reads ADS PLC values, publishes Bellone MQTT data,
stores data in the configured MySQL database, and reports status changes.
"""
import json
import logging
import signal
import threading
import time
from datetime import datetime

import database as db
import config
import gvl
import local_to_aws_data_sync as data_sync
import mqtt_service as mqtt
import plc
import web_service as web

logging.basicConfig(
    level=config.LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("bellone-cloud")

running = True


def stop_app(signum, frame):
    global running
    logger.info("Shutdown requested")
    running = False


signal.signal(signal.SIGINT, stop_app)
signal.signal(signal.SIGTERM, stop_app)


def read_items():
    for controller in gvl.parameter_list:
        for controller_config in controller["controllers"]:
            connection = plc.get_connection(controller_config["controller_net_id"])
            if connection is None:
                continue

            for item in controller_config["items"]:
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
                        if "columnName" in parameter:
                            db_item[parameter["columnName"]] = value
                    except Exception as exc:
                        logger.warning(
                            "Cannot read %s from PLC %s: %s",
                            parameter["PLCVariableName"],
                            controller_config["controller_net_id"],
                            exc,
                        )
                yield db_item, mqtt_item


def publish_requested_data(output_items):
    payload = {
        "device_type": gvl.parameter_list[0]["device_type"],
        "items": output_items,
    }
    mqtt.publish(gvl.parameter_list[0]["mqtt_topic"], json.dumps(payload))


def handle_status_change(item_id, db_item, previous_status):
    key = str(item_id)
    trip_status = db_item.get("trip_status")
    actual_status = db_item.get("actual_status")
    old = previous_status.get(key)

    if old is None:
        previous_status[key] = {
            "trip_status": trip_status,
            "actual_status": actual_status,
        }
        return

    changed = (
        ("trip_status" in db_item and trip_status != old["trip_status"])
        or ("actual_status" in db_item and actual_status != old["actual_status"])
    )
    if not changed:
        return

    if "trip_status" in db_item and trip_status != old["trip_status"]:
        if trip_status:
            description = f"{db_item['name']} has tripped"
            if "Domestic" in db_item["name"]:
                blu_response = web.send_blu_alert_for_domestic(description)
            elif "flush" in db_item["name"].lower():
                blu_response = web.send_blu_alert_for_flushing(description)
            else:
                blu_response = None

            ticket_id = "N/A"
            if blu_response:
                ticket_id = blu_response.get("data", {}).get("id", "N/A")

            alert_id = db.insert_pump_trip_alert(
                f"{description}. Blu App ticket raised. Ticket ID: {ticket_id}",
                1,
            )
            if alert_id:
                db.insert_blu_ticket_record(alert_id, ticket_id)
        else:
            db.insert_pump_trip_alert(
                f"{db_item['name']} trip status has been reset",
                3,
            )
        mqtt.publish(config.MQTT_TOPICS["alerts"], "new-alert-notification")

    if "actual_status" in db_item and actual_status != old["actual_status"]:
        description = f"{db_item['name']} switched {'ON' if actual_status else 'OFF'}"
        db.insert_pump_trip_alert(description, 3)
        mqtt.publish(config.MQTT_TOPICS["alerts"], "new-alert-notification")

    previous_status[key] = {
        "trip_status": trip_status,
        "actual_status": actual_status,
    }


def data_retrieval_repeater():
    now = datetime.now()
    last_db_minute = (now.year, now.month, now.day, now.hour, now.minute // 10)
    previous_status = {}

    while running:
        now = datetime.now()
        output_items = []
        db_records = []

        for db_item, mqtt_item in read_items():
            output_items.append(mqtt_item)
            db_records.append(db_item)
            handle_status_change(db_item["id"], db_item, previous_status)

        if gvl.sendMqttData:
            publish_requested_data(output_items)
            gvl.sendMqttData = False

        minute_bucket = (now.year, now.month, now.day, now.hour, now.minute // 10)
        if minute_bucket != last_db_minute:
            data_sync.sync_records()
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
    logger.info("Starting Bellone cloud application")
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
