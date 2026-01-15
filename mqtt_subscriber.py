import json
import ssl
import paho.mqtt.client as mqtt

BROKER = "ebbf414776ce4af5aeb9814108d073e4.s1.eu.hivemq.cloud"
PORT = 8883
USERNAME = "merinprakash408"
PASSWORD = "Cerin&dora@4002"
TOPIC = "aquasense/water"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Connected to HiveMQ")
        client.subscribe(TOPIC, qos=1)
        print("📡 Subscribed to:", TOPIC)
    else:
        print("❌ Connection failed:", rc)

def on_message(client, userdata, msg):
    payload = msg.payload.decode()
    print("📥 Received:", payload)

client = mqtt.Client()
client.username_pw_set(USERNAME, PASSWORD)
client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT)
client.loop_forever()
