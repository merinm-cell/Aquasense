import paho.mqtt.client as mqtt
import json
import time
import random
import ssl
import uuid

BROKER = "ebbf414776ce4af5aeb9814108d073e4.s1.eu.hivemq.cloud"
PORT = 8883
USERNAME = "merinprakash408"
PASSWORD = "Cerin&dora@4002"
TOPIC = "water/quality/data"

# 🔑 UNIQUE CLIENT ID
CLIENT_ID = f"publisher-{uuid.uuid4()}"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Publisher connected to HiveMQ")
    else:
        print("❌ Publisher connection failed:", rc)

client = mqtt.Client(client_id=CLIENT_ID, clean_session=True)
client.username_pw_set(USERNAME, PASSWORD)
client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

client.on_connect = on_connect

client.connect(BROKER, PORT, keepalive=60)
client.loop_start()

print("🚀 Publishing data...")

while True:
    data = {
        "temperature": round(random.uniform(24, 30), 2),
        "ph": round(random.uniform(6.5, 8.0), 2),
        "turbidity": round(random.uniform(10, 20), 2)
    }

    payload = json.dumps(data)
    client.publish(TOPIC, payload, qos=1)
    print("📤 Sent:", payload)

    time.sleep(2)
