import logging
import ssl

try:
    import paho.mqtt.client as mqtt
except (ImportError, OSError):
    mqtt = None

import gvl

LOGGER = logging.getLogger(__name__)
mqttc = mqtt.Client() if mqtt is not None else None
_mqtt_state = 'unknown'
_server_warning_logged = False
_publish_warning_logged = False


def handle_message(topic, payload):
    if topic == 'bellonapumps-ask' and payload == 'send-data':
        gvl.sendMqttData = True


def on_connect(client, userdata, flags, rc):
    global _mqtt_state
    if rc != 0:
        if _mqtt_state != 'connection-failed':
            LOGGER.error("MQTT connection rejected with result code %s", rc)
            _mqtt_state = 'connection-failed'
        return
    if _mqtt_state != 'connected':
        LOGGER.info("MQTT connected")
        _mqtt_state = 'connected'
    client.subscribe('bellonapumps-ask', qos=0)


def on_disconnect(client, userdata, rc):
    global _mqtt_state
    if _mqtt_state != 'disconnected':
        LOGGER.warning("MQTT disconnected (rc=%s)", rc)
        _mqtt_state = 'disconnected'


def on_message(client, userdata, msg):
    try:
        handle_message(msg.topic, msg.payload.decode('utf-8'))
    except Exception:
        LOGGER.exception("Invalid MQTT message on %s", msg.topic)


if mqttc is not None:
    mqttc.on_connect = on_connect
    mqttc.on_disconnect = on_disconnect
    mqttc.on_message = on_message


def connect():
    global _server_warning_logged
    if mqtt is None or mqttc is None:
        if not _server_warning_logged:
            LOGGER.warning("MQTT unavailable: paho-mqtt package is not installed")
            _server_warning_logged = True
        return
    if not gvl.mqtt_broker_details['server_url']:
        if not _server_warning_logged:
            LOGGER.warning("MQTT server is not configured; set BELLONE_MQTT_SERVER")
            _server_warning_logged = True
        return
    if gvl.mqtt_broker_details['user']:
        mqttc.username_pw_set(
            gvl.mqtt_broker_details['user'],
            gvl.mqtt_broker_details['pass']
        )
    if gvl.mqtt_broker_details['use_tls']:
        mqttc.tls_set(tls_version=ssl.PROTOCOL_TLSv1_2)

    mqttc.reconnect_delay_set(min_delay=5, max_delay=300)
    try:
        mqttc.connect_async(
            gvl.mqtt_broker_details['server_url'],
            gvl.mqtt_broker_details['port'],
            keepalive=60
        )
        mqttc.loop_start()
    except Exception as exc:
        LOGGER.error("MQTT connection could not be started: %s", exc)


def subscribe(topic):
    if mqttc is not None and mqttc.is_connected():
        mqttc.subscribe(topic, qos=0)


def publish(topic, message):
    global _publish_warning_logged
    if mqttc is None or mqtt is None:
        if not _publish_warning_logged:
            LOGGER.warning("MQTT publish skipped; MQTT package is unavailable")
            _publish_warning_logged = True
        return False
    if not mqttc.is_connected():
        if not _publish_warning_logged:
            LOGGER.warning("MQTT publish skipped; broker is disconnected")
            _publish_warning_logged = True
        return False
    result = mqttc.publish(topic, message, qos=0)
    return result.rc == mqtt.MQTT_ERR_SUCCESS


def shutdown():
    if mqttc is not None:
        try:
            mqttc.disconnect()
            mqttc.loop_stop()
        except Exception:
            LOGGER.exception("MQTT shutdown encountered an error")
