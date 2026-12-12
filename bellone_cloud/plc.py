import logging
import time
import threading

import gvl

LOGGER = logging.getLogger(__name__)
plc_in = None
plc_out = None
pyads = None
PYADS_AVAILABLE = False
PLC_CONNECTED = False
_stop_event = threading.Event()
_import_warning_logged = False
_state = 'unknown'
_last_unavailable_log = 0.0


def _load_pyads():
    global pyads, PYADS_AVAILABLE, _import_warning_logged
    if PYADS_AVAILABLE:
        return True
    try:
        import pyads as ads
        pyads = ads
        PYADS_AVAILABLE = True
        return True
    except (ImportError, PermissionError, OSError) as exc:
        if not _import_warning_logged:
            LOGGER.warning(
                "PLC unavailable: pyads/TcAdsDll.dll could not be loaded: %s",
                exc
            )
            _import_warning_logged = True
        return False
    except Exception as exc:
        if not _import_warning_logged:
            LOGGER.warning("PLC unavailable: unexpected pyads import error: %s", exc)
            _import_warning_logged = True
        return False


def open_controller(controller_net_id: str):
    if not _load_pyads():
        raise RuntimeError("PLC library is unavailable")
    connection = pyads.Connection(controller_net_id, gvl.controller_port)
    connection.open()
    return connection


def check_controller_availability():
    global plc_in, plc_out, PLC_CONNECTED
    retry_delay = 10

    while True:
        if _stop_event.is_set():
            break

        if not _load_pyads():
            PLC_CONNECTED = False
            _log_status_change(False)
            retry_delay = 300
            if _stop_event.wait(retry_delay):
                break
            continue

        if PLC_CONNECTED:
            try:
                plc_in.read_by_name(
                    'GVL.controller_available',
                    pyads.PLCTYPE_BOOL
                )
                if _stop_event.wait(10):
                    break
                continue
            except Exception as exc:
                PLC_CONNECTED = False
                _log_status_change(False, exc)
                _close_connections()
                if _stop_event.wait(retry_delay):
                    break
                retry_delay = min(retry_delay * 2, 300)
                continue

        new_plc_in = None
        new_plc_out = None
        try:
            first = gvl.parameter_list[0]['controllers'][0]
            new_plc_in = open_controller(first['controller_net_id'])
            new_plc_out = open_controller(first['controller_net_id'])
            available = new_plc_in.read_by_name(
                'GVL.controller_available',
                pyads.PLCTYPE_BOOL
            )
            plc_in = new_plc_in
            plc_out = new_plc_out
            PLC_CONNECTED = True
            _log_status_change(True)
            retry_delay = 10
            LOGGER.debug("PLC controller available=%s", available)
        except Exception as exc:
            PLC_CONNECTED = False
            _log_status_change(False, exc)
            for connection in (new_plc_out, new_plc_in):
                if connection is not None:
                    try:
                        connection.close()
                    except Exception:
                        LOGGER.debug("Failed closing PLC connection", exc_info=True)
            if _stop_event.wait(retry_delay):
                break
            retry_delay = min(retry_delay * 2, 300)

    PLC_CONNECTED = False
    _close_connections()


def _close_connections():
    global plc_in, plc_out
    for connection in (plc_out, plc_in):
        if connection is not None:
            try:
                connection.close()
            except Exception:
                LOGGER.debug("Failed closing PLC connection", exc_info=True)
    plc_in = None
    plc_out = None


def _log_status_change(connected: bool, error=None):
    global _state, _last_unavailable_log
    new_state = 'connected' if connected else 'unavailable'
    now = time.monotonic()

    if new_state == 'connected':
        if _state == 'unavailable':
            LOGGER.info("PLC status changed: unavailable -> connected")
        elif _state != 'connected':
            LOGGER.info("PLC connected")
        _state = new_state
        _last_unavailable_log = 0.0
        return

    if _state != 'unavailable':
        _state = 'unavailable'
        _last_unavailable_log = now
        if error is not None:
            LOGGER.warning(
                "PLC unavailable; reconnecting in background: %s",
                error,
                exc_info=True
            )
        return

    if now - _last_unavailable_log >= 300:
        LOGGER.info("PLC is still unavailable")
        _last_unavailable_log = now


def shutdown():
    global PLC_CONNECTED
    _stop_event.set()
    PLC_CONNECTED = False
    _close_connections()


def read(controller, variable_name, data_type):
    if not _load_pyads():
        raise RuntimeError("PLC library is unavailable")
    data_type_value = _resolve_data_type(data_type)
    connection = pyads.Connection(controller['controller_net_id'], gvl.controller_port)
    connection.open()
    try:
        return connection.read_by_name('GVL.' + variable_name, data_type_value)
    finally:
        connection.close()


def write(variable_name, value, data_type):
    if not _load_pyads():
        raise RuntimeError("PLC library is unavailable")
    if plc_out is None:
        raise RuntimeError("PLC output connection is not available")
    plc_out.write_by_name(
        'GVL.' + variable_name,
        value,
        _resolve_data_type(data_type)
    )


def _resolve_data_type(data_type):
    if not isinstance(data_type, str):
        return data_type
    return {
        'BOOL': pyads.PLCTYPE_BOOL,
        'INT': pyads.PLCTYPE_INT,
        'DINT': pyads.PLCTYPE_DINT,
        'REAL': pyads.PLCTYPE_REAL,
    }.get(data_type)
