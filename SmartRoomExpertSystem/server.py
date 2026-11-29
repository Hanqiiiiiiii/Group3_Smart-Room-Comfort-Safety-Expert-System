
# server.py

from fastapi import FastAPI
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from threading import Lock

# Create FastAPI application
app = FastAPI(title="Smart Room Sensor API")

latest_reading = None
reading_lock = Lock()


# Sensor data model
class SensorData(BaseModel):
    temperature: float = Field(ge=-40, le=80)
    humidity: float = Field(ge=0, le=100)
    light_raw: int = Field(ge=0, le=65535)
    motion: int = Field(ge=0, le=1)


# Test API connection
@app.get("/")
def home():
    return {
        "message": "Smart Room API is running"
    }


# Receive sensor readings from Pico WH
@app.post("/sensor")
def receive_sensor(data: SensorData):
    global latest_reading

    # Your LDR: lower ADC value means brighter
    brightness = 100 - (
        data.light_raw / 65535 * 100
    )

    record = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "temperature": data.temperature,
        "humidity": data.humidity,
        "light_raw": data.light_raw,
        "brightness": round(brightness, 1),
        "motion": data.motion
    }

    with reading_lock:
        latest_reading = record

    print("Received sensor data:", record)

    return {
        "message": "Sensor data received",
        "data": record
    }


# Get latest sensor reading
@app.get("/latest")
def get_latest():
    with reading_lock:
        if latest_reading is None:
            return {
                "message": "Waiting for sensor data"
            }

        return latest_reading.copy()
