# simulator.py
import json
import random
import time
from datetime import datetime
import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PORT = 1883
DEVICE_ID = "test-device-01"
TOPIC = f"water/{DEVICE_ID}/sensor"

client = mqtt.Client()
client.connect(BROKER, PORT, 60)
client.loop_start()

try:
    while True:
        payload = {
            "pH": round(random.uniform(5.0, 9.0), 2),
            "turbidity": round(random.uniform(0.5, 12.0), 2),
            "temperature": round(random.uniform(18.0, 36.0), 2),
            "timestamp": datetime.utcnow().isoformat()
        }
        client.publish(TOPIC, json.dumps(payload))
        print("Published:", payload)
        time.sleep(4)
except KeyboardInterrupt:
    client.loop_stop()
    client.disconnect()
    print("Simulator stopped.")