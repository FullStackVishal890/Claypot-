import json
import logging
import os
import signal
import threading
from datetime import datetime

import database as db
import gvl
import mqtt_service as mqtt
import plc
from local_to_aws_data_sync import sync_records

logging.basicConfig(
    level=os.getenv('BELLONE_LOG_LEVEL', 'INFO'),
    format='%(asctime)s %(levelname)s %(name)s %(message)s'
)
LOGGER = logging.getLogger(__name__)

last_values = {}
db_written_minute = None
_stop_event = threading.Event()


def build_pump_payload():
    payload = {'device_type': 'pumps', 'items': []}
    db_items = []
    if not plc.PLC_CONNECTED:
        return payload, db_items

    for controller in gvl.parameter_list[0]['controllers']:
        connection = None
        try:
            connection = plc.open_controller(controller['controller_net_id'])
            for item in controller['items']:
                mqtt_item = {
                    'item_id': item['id'],
                    'item_name': item['name'],
                    'parameters': {}
                }
                db_item = {'id': item['id'], 'name': item['name']}

                for parameter in item['parameters']:
                    variable = parameter['PLCVariableName']
                    try:
                        value = plc.read(
                            controller,
                            variable,
                            parameter['PLCVariableDataType']
                        )
                        mqtt_name = parameter['MQTTVariableName']
                        mqtt_item['parameters'][mqtt_name] = value
                        if 'columnName' in parameter:
                            db_item[parameter['columnName']] = value

                        key = (item['id'], variable)
                        previous = last_values.get(key)
                        if previous is not None and previous != value:
                            gvl.sendMqttData = True
                            if parameter.get('columnName') == 'trip_status' and value:
                                alert_id = db.insert_pump_trip_alert(
                                    f"{item['name']} has tripped", 1
                                )
                                mqtt.publish('bellona_alerts', 'new-alert-notification')
                                if alert_id:
                                    LOGGER.info("Pump trip alert created for %s", item['name'])
                            if parameter.get('columnName') == 'actual_status':
                                db.insert_record(db_item)
                        last_values[key] = value
                    except Exception:
                        LOGGER.exception(
                            "PLC read failed for %s/%s",
                            item['name'],
                            variable
                        )

                if 'Pump' in item['name']:
                    payload['items'].append(mqtt_item)
                if item.get('dbWrite', True):
                    db_items.append(db_item)
        except Exception:
            LOGGER.exception(
                "PLC controller unavailable: %s",
                controller['controller_net_id']
            )
        finally:
            if connection:
                try:
                    connection.close()
                except Exception:
                    LOGGER.exception("PLC connection close failed")

    return payload, db_items


def polling_loop():
    global db_written_minute
    while not _stop_event.is_set():
        now = datetime.now()
        payload, db_items = build_pump_payload()

        if gvl.sendMqttData and plc.PLC_CONNECTED:
            mqtt.publish(gvl.parameter_list[0]['mqtt_topic'], json.dumps(payload))
            gvl.sendMqttData = False

        if now.minute == 30 and db_written_minute != now.minute:
            sync_records()
            for db_item in db_items:
                if db_item.get('id') == 'dieselPumpFuel':
                    value = db_item.get('fuelLevel')
                    if value is not None:
                        db.insert_diesel_fuel_level(value)
                else:
                    db.insert_record(db_item)
            db_written_minute = now.minute
        elif now.minute != 30:
            db_written_minute = None

        if _stop_event.wait(1):
            break


def _handle_shutdown_signal(signum, frame):
    LOGGER.info("Shutdown requested (signal=%s)", signum)
    _stop_event.set()


def main():
    logging.info("Starting Bellone pump service")
    signal.signal(signal.SIGINT, _handle_shutdown_signal)
    if hasattr(signal, 'SIGTERM'):
        signal.signal(signal.SIGTERM, _handle_shutdown_signal)
    plc_thread = threading.Thread(
        target=plc.check_controller_availability,
        name='plc-reconnect-loop'
    )
    plc_thread.start()
    mqtt.connect()
    polling_thread = threading.Thread(
        target=polling_loop,
        name='polling-loop'
    )
    polling_thread.start()
    try:
        while not _stop_event.wait(60):
            pass
    finally:
        _stop_event.set()
        plc.shutdown()
        mqtt.shutdown()
        plc_thread.join(timeout=5)
        polling_thread.join(timeout=5)


if __name__ == '__main__':
    main()
