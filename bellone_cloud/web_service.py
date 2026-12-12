import json
import logging
import os

import requests

import gvl

LOGGER = logging.getLogger(__name__)
ZONE_DATA_URL = os.getenv('BELLONE_ZONE_DATA_URL', '')
PARAM_DATA_SEND_URL = os.getenv('BELLONE_PARAM_DATA_URL', '')


def get_zone_data():
    if not ZONE_DATA_URL:
        LOGGER.warning("BELLONE_ZONE_DATA_URL is not configured")
        return False
    payload = {
        'client_id': gvl.client_id,
        'location_id': gvl.location_id,
        'zone_id': gvl.zone_id,
    }
    try:
        response = requests.post(ZONE_DATA_URL, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, json.JSONDecodeError):
        LOGGER.exception("Zone data request failed")
        return False

    if not data.get('dataAvailable'):
        LOGGER.warning("No zone data is available")
        return False
    zone = data['data']
    gvl.zone_name = zone.get('zone_name', '')
    gvl.controller_port = zone.get('controller_port', gvl.controller_port)
    gvl.mqtt_broker_details = zone.get('mqttData', gvl.mqtt_broker_details)
    gvl.parameter_list = zone.get('parameter_list', gvl.parameter_list)
    return bool(gvl.parameter_list)


def send_param_data(param_id, param_value):
    if not PARAM_DATA_SEND_URL:
        return False
    try:
        response = requests.post(
            PARAM_DATA_SEND_URL,
            json={'param_id': param_id, 'param_value': param_value},
            timeout=10
        )
        response.raise_for_status()
        return True
    except requests.RequestException:
        LOGGER.exception("Parameter data request failed")
        return False


def send_blu_alert(description: str, category_id: int):
    url = os.getenv('BELLONE_BLU_ALERT_URL', '')
    authkey = os.getenv('BELLONE_BLU_AUTHKEY', '')
    if not url or not authkey:
        LOGGER.warning("Blu alert configuration is incomplete")
        return None
    payload = {
        'owntype': 'O',
        'building': 'Bellona',
        'wing': '',
        'unitno': '000',
        'name': 'Bellona',
        'mobile': '0000000000',
        'email': os.getenv('BELLONE_BLU_EMAIL', ''),
        'category_id': category_id,
        'description': description,
        'authkey': authkey,
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, json.JSONDecodeError):
        LOGGER.exception("Blu alert request failed")
        return None


def sendMail(subject: str, body: str, recipients: str):
    if not gvl.email_details['url']:
        LOGGER.warning("Email URL is not configured")
        return False
    payload = {
        'quantumEmailAlert': True,
        'username': gvl.email_details['username'],
        'password': gvl.email_details['password'],
        'emailSubject': subject,
        'emailBody': body,
        'recipients': recipients,
    }
    try:
        response = requests.post(gvl.email_details['url'], json=payload, timeout=10)
        response.raise_for_status()
        return True
    except requests.RequestException:
        LOGGER.exception("Email request failed")
        return False
