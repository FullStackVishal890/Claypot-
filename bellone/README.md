# Bellone Cloud Application

This folder contains the cloud-safe Bellone application. Runtime infrastructure
settings are read from environment variables. MQTT topics and MySQL table names
are centralized in `config.py`.

## Run locally

```powershell
cd C:\Vishal\bellone
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Set the required MQTT, PLC, and database values as process environment variables.
python main.py
```

DB and MQTT are optional at startup. The application logs connection errors and
continues retrying.
