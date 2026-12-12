# bellone_cloud

This folder contains the cloud-safe Bellone application. Runtime infrastructure
settings are read from environment variables. MQTT topics and MySQL table names
are centralized in `config.py`.

## Run locally

```powershell
cd C:\Vishal\bellone_cloud
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Keep PLC access disabled for a safe laptop-only run.
$env:PLC_ENABLED="false"
# Set MQTT values only if a local broker is running.
$env:MQTT_BROKER_HOST=""
# Leave DB_HOST empty if no database is available.
$env:DB_HOST=""
python main.py
```

## Environment keys

Set these in PowerShell or in the cloud service environment:

```powershell
# MQTT
$env:MQTT_BROKER_HOST=""
$env:MQTT_PORT="8883"
$env:MQTT_USERNAME=""
$env:MQTT_PASSWORD=""
$env:MQTT_TLS="true"

# Cloud database
$env:DB_HOST=""
$env:DB_PORT="3306"
$env:DB_NAME="bellona_db"
$env:DB_USER=""
$env:DB_PASSWORD=""
$env:DB_CONNECT_TIMEOUT="10"

# Optional local database fallback
$env:LOCAL_DB_ENABLED="false"
$env:LOCAL_DB_HOST="127.0.0.1"
$env:LOCAL_DB_PORT="3306"
$env:LOCAL_DB_NAME=""
$env:LOCAL_DB_USER=""
$env:LOCAL_DB_PASSWORD=""
$env:LOCAL_DB_CONNECT_TIMEOUT="5"

# PLC access (defaults to true for deployment)
$env:PLC_ENABLED="false"

# Optional MQTT/topic overrides
$env:BELLONE_MQTT_DATA_TOPIC="bellonapumps"
$env:BELLONE_MQTT_REQUEST_TOPIC="bellonapumps-ask"
$env:BELLONE_MQTT_ALERT_TOPIC="bellona_alerts"

# Optional table overrides
$env:BELLONE_TABLE_PUMP="bellona_water_pumps"
$env:BELLONE_TABLE_BLU_TICKET="bellona_blu_app_ticket_record"
$env:BELLONE_TABLE_ALERT="bellona_alerts"
$env:BELLONE_TABLE_DIESEL="bellona_DieselPump_storage"
$env:BELLONE_TABLE_ELECTRIC_METER="quantum_electric_meters"
$env:BELLONE_LOCAL_TABLE_PUMP="local_bellona_water_pumps"
$env:BELLONE_LOCAL_TABLE_DIESEL="local_bellona_DieselPump_storage"

# Optional email/Blu/Mongo/HTTP settings
$env:EMAIL_SERVICE_URL=""
$env:EMAIL_USERNAME=""
$env:EMAIL_PASSWORD=""
$env:BLU_APP_URL=""
$env:BLU_APP_AUTHKEY=""
$env:BLU_APP_BUILDING="Bellona"
$env:BLU_APP_NAME="Bellona"
$env:BLU_APP_EMAIL=""
$env:BLU_DOMESTIC_CATEGORY_ID="291"
$env:BLU_FLUSH_CATEGORY_ID="292"
$env:PARAM_DATA_URL=""
$env:HTTP_TIMEOUT_SECONDS="10"
$env:MONGO_URI=""
$env:MONGO_DATABASE=""
$env:MONGO_COLLECTION=""
$env:LOG_LEVEL="INFO"
```

MQTT is optional at startup: the client retries its initial connection with
increasing delays, then uses Paho's reconnect loop after a disconnect. MySQL
connections are retried up to three times per operation. If
`LOCAL_DB_ENABLED=true`, locally queued pump and diesel records are transferred
to the cloud database at the next ten-minute boundary; this is not a continuous
database retry loop. Confirm the local and cloud table schemas match the SQL
used by the application before enabling the fallback.
