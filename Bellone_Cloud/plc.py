"""bellone_cloud/plc.py

Bellone ADS PLC connection and availability monitoring.
"""
import logging
import threading
import time

try:
    import pyads
except Exception:
    pyads = None

    import config
import gvl

logger = logging.getLogger(__name__)
_connections = {}
_lock = threading.Lock()


def get_connection(net_id: str):
    if not config.PLC["enabled"]:
        return None
    if pyads is None:
        logger.warning("pyads is unavailable; PLC connection is disabled")
        return None
    with _lock:
        connection = _connections.get(net_id)
        if connection is not None:
            try:
                if connection.is_open:
                    return connection
            except Exception:
                pass
        connection = pyads.Connection(net_id, gvl.controller_port)
        try:
            connection.open()
            _connections[net_id] = connection
            return connection
        except Exception as exc:
            logger.warning("Cannot connect to Bellone PLC %s: %s", net_id, exc)
            return None


def check_controller_availability():
    while True:
        available = False
        for controller in gvl.parameter_list[0]["controllers"]:
            net_id = controller["controller_net_id"]
            connection = get_connection(net_id)
            if connection is not None:
                try:
                    connection.read_by_name("GVL.controller_available", pyads.PLCTYPE_BOOL)
                    available = True
                except Exception as exc:
                    logger.warning("PLC %s is not responding: %s", net_id, exc)
        if not available:
            time.sleep(10)
        else:
            time.sleep(30)


def start_availability_monitor():
    threading.Thread(
        target=check_controller_availability,
        name="plc-availability",
        daemon=True,
    ).start()


def set_lighting_auto(value: bool):
    for controller in gvl.parameter_list[0]["controllers"]:
        connection = get_connection(controller["controller_net_id"])
        if connection is not None:
            connection.write_by_name("GVL.lightingBelloneAuto", value, pyads.PLCTYPE_BOOL)
