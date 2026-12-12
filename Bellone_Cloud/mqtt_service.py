"""bellone_cloud/mqtt_service.py

Bellone MQTT connection, subscription, publishing, and reconnect handling.
"""
import logging
import ssl
import threading
import time

import paho.mqtt.client as mqtt

import config
import gvl

logger = logging.getLogger(__name__)


def _new_client() -> mqtt.Client:
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        client = mqtt.Client()
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.on_publish = on_publish
    client.on_subscribe = on_subscribe
    return client


def handle_message(topic: str, payload: str) -> None:
    if topic == config.MQTT_TOPICS["request"] and payload.strip().lower() == "send-data":
        gvl.sendMqttData = True


def on_connect(client, userdata, flags, reason_code, properties=None):
    if getattr(reason_code, "value", reason_code) != 0:
        logger.error("MQTT connection refused: %s", reason_code)
        return
    logger.info("MQTT connected")
    client.subscribe(config.MQTT_TOPICS["request"], qos=1)


def on_disconnect(client, userdata, disconnect_flags, reason_code=None, properties=None):
    if reason_code is None:
        reason_code = disconnect_flags
    logger.warning("MQTT disconnected: %s", reason_code)


def on_message(client, userdata, msg):
    try:
        handle_message(msg.topic, msg.payload.decode("utf-8"))
    except Exception as exc:
        logger.exception("Invalid MQTT message: %s", exc)


def on_publish(client, userdata, mid, reason_code=None, properties=None):
    pass


def on_subscribe(client, userdata, mid, reason_codes=None, properties=None):
    logger.info("MQTT subscription confirmed")


mqttc = _new_client()


def connect():
    host = gvl.mqtt_broker_details["server_url"]
    if not host:
        logger.error("MQTT_BROKER_HOST is not configured")
        return False

    mqttc.username_pw_set(
        gvl.mqtt_broker_details["user"],
        gvl.mqtt_broker_details["pass"],
    )
    if gvl.mqtt_broker_details["tls"]:
        mqttc.tls_set(tls_version=ssl.PROTOCOL_TLS)
    mqttc.reconnect_delay_set(min_delay=2, max_delay=60)

    def retry_loop():
        delay = 2
        while True:
            try:
                rc = mqttc.connect(host, gvl.mqtt_broker_details["port"], keepalive=60)
                if rc == 0:
                    mqttc.loop_start()
                    return
            except Exception as exc:
                logger.warning("Unable to connect to MQTT: %s", exc)
            time.sleep(delay)
            delay = min(delay * 2, 60)

    threading.Thread(target=retry_loop, name="mqtt-retry", daemon=True).start()
    return True


def subscribe(topic: str, qos: int = 1):
    if mqttc.is_connected():
        mqttc.subscribe(topic, qos=qos)


def publish(topic: str, message) -> bool:
    if not mqttc.is_connected():
        logger.warning("MQTT is unavailable; message was not published")
        return False
    result = mqttc.publish(topic, message, qos=1)
    return result.rc == mqtt.MQTT_ERR_SUCCESS
