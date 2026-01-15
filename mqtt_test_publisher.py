import json
import time
import random
import ssl
import paho.mqtt.client as mqtt

BROKER = "ebbf414776ce4af5aeb9814108d073e4.s1.eu.hivemq.cloud"
PORT = 8883
USERNAME = "merinprakash408"
PASSWORD = "Cerin&dora@4002"
TOPIC = "aquasense/water"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("🚀 Sender connected to HiveMQ Cloud")
    else:
        print("❌ Sender connection failed:", rc)

client = mqtt.Client()
client.username_pw_set(USERNAME, PASSWORD)
client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

client.on_connect = on_connect

client.connect(BROKER, PORT)

# 🔥 THIS IS MANDATORY
client.loop_start()

while True:
    data = {
        "device_id": "esp32_test",
        "temperature": round(random.uniform(25.0, 35.0), 2),
        "ph": round(random.uniform(6.5, 8.5), 2),
        "turbidity": round(random.uniform(1.0, 6.0), 2)
    }

    payload = json.dumps(data)
    result = client.publish(TOPIC, payload, qos=1)

    if result.rc == mqtt.MQTT_ERR_SUCCESS:
        print("📤 Sent:", payload)
    else:
        print("❌ Publish failed")

    time.sleep(4)
