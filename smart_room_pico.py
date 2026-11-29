
# smart_room_pico.py
# Raspberry Pi Pico WH
# DHT22 + LDR + PIR + Wi-Fi

from machine import Pin, ADC
import dht
import time
import network
import ujson
import urequests

# ============================
# 1. WIFI CONFIGURATION
# ============================

WIFI_SSID = "wifi name"
WIFI_PASSWORD = "wifi password"
SERVER_URL = "http://192.168.0.108:8000/sensor"


# ============================
# 2. SENSOR SETUP
# ============================

dht_sensor = dht.DHT22(Pin(15))
ldr_sensor = ADC(Pin(26))
pir_sensor = Pin(16, Pin.IN)


# ============================
# 3. CONNECT TO WIFI
# ============================

def connect_wifi():

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():

        print("Connecting to Wi-Fi...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

        for i in range(20):

            if wlan.isconnected():
                break

            time.sleep(1)

    if wlan.isconnected():

        print("Wi-Fi connected!")
        print("Pico IP:", wlan.ifconfig()[0])

    else:
        print("Wi-Fi connection failed!")

    return wlan


# ============================
# 4. READ SENSOR DATA
# ============================

def read_sensors():

    # DHT22
    dht_sensor.measure()

    temperature = dht_sensor.temperature()
    humidity = dht_sensor.humidity()

    # LDR
    light_raw = ldr_sensor.read_u16()

    brightness = 100 - (
        light_raw / 65535 * 100
    )

    # PIR
    motion = pir_sensor.value()

    print("---------------------------")
    print("Temperature:", temperature, "C")
    print("Humidity:", humidity, "%")
    print("LDR Raw Value:", light_raw)
    print("Brightness:", round(brightness, 1), "%")

    if motion == 1:
        print("PIR: MOTION DETECTED")
    else:
        print("PIR: NO MOTION")

    return {
        "temperature": temperature,
        "humidity": humidity,
        "light_raw": light_raw,
        "motion": motion
    }


# ============================
# 5. SEND DATA TO FASTAPI
# ============================

def send_data(data):

    response = None

    try:

        response = urequests.post(
            SERVER_URL,
            data=ujson.dumps(data),
            headers={
                "Content-Type": "application/json"
            }
        )

        print("HTTP Status:", response.status_code)

        if response.status_code == 200:
            print("Data sent successfully!")
        else:
            print("Server rejected the data")
            print(response.text)

    except Exception as e:
        print("Failed to send data:", e)

    finally:
        if response is not None:
            response.close()


# ============================
# 6. MAIN PROGRAM
# ============================

print("============================")
print(" SMART ROOM EXPERT SYSTEM")
print("============================")

wlan = connect_wifi()

print("Waiting 30 seconds for PIR...")
time.sleep(30)

while True:

    try:

        if not wlan.isconnected():
            wlan = connect_wifi()

        # Read all three sensors
        data = read_sensors()

        # Send data if Wi-Fi is available
        if wlan.isconnected():
            send_data(data)
        else:
            print("Wi-Fi unavailable")

    except Exception as e:
        print("Sensor error:", e)

    print("---------------------------\n")

    time.sleep(2)
