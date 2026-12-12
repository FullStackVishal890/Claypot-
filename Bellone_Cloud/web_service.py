"""bellone_cloud/web_service.py

Optional Bellone HTTP integrations. All URLs, credentials, and category IDs
are environment-driven.
"""
import json
import logging

import requests

import config
import gvl

logger = logging.getLogger(__name__)


def send_blu_alert(description: str, category_id: int):
    url = config.BLU_APP["url"]
    authkey = config.BLU_APP["authkey"]
    if not url or not authkey:
        logger.warning("Blu App integration is not configured")
        return None
    payload = {
        "owntype": "O",
        "building": config.BLU_APP["building"],
        "wing": "",
        "unitno": "000",
        "name": config.BLU_APP["name"],
        "mobile": "0000000000",
        "email": config.BLU_APP["email"],
        "category_id": category_id,
        "description": description,
        "authkey": authkey,
    }
    try:
        response = requests.post(
            url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            timeout=config.HTTP["timeout_seconds"],
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        logger.error("Blu App request failed: %s", exc)
        return None
    except json.JSONDecodeError as exc:
        logger.error("Blu App returned invalid JSON: %s", exc)
        return None


def send_blu_alert_for_domestic(description: str):
    return send_blu_alert(description, config.BLU_APP["domestic_category_id"])


def send_blu_alert_for_flushing(description: str):
    return send_blu_alert(description, config.BLU_APP["flush_category_id"])


def send_param_data(param_id, param_value):
    url = config.HTTP["param_data_url"]
    if not url:
        logger.warning("PARAM_DATA_URL is not configured")
        return None
    try:
        response = requests.post(
            url,
            json={"param_id": param_id, "param_value": param_value},
            headers={"Connection": "close"},
            timeout=config.HTTP["timeout_seconds"],
        )
        response.raise_for_status()
        return response.json() if response.content else None
    except requests.RequestException as exc:
        logger.error("Parameter update failed: %s", exc)
        return None


def send_mail(subject: str, body: str, recipients):
    if not gvl.email_details["url"]:
        logger.warning("Email integration is not configured")
        return False
    payload = {
        "quantumEmailAlert": True,
        "username": gvl.email_details["username"],
        "password": gvl.email_details["password"],
        "emailSubject": subject,
        "emailBody": body,
        "recipients": recipients,
    }
    try:
        response = requests.post(
            gvl.email_details["url"],
            json=payload,
            timeout=config.HTTP["timeout_seconds"],
        )
        response.raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.error("Email request failed: %s", exc)
        return False
