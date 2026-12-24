FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY status_writer.py bridge_mqtt.py bridge_direct.py ./

# Default: MQTT mode (no radio access needed)
CMD ["python", "bridge_mqtt.py"]