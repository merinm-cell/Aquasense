import paho.mqtt.client as mqtt
from datetime import datetime
import ssl
import json
import uuid

BROKER = "ebbf414776ce4af5aeb9814108d073e4.s1.eu.hivemq.cloud"
PORT = 8883
USERNAME = "merinprakash408"
PASSWORD = "Cerin&dora@4002"
TOPIC = "water/quality/data"

# 🔑 UNIQUE CLIENT ID
CLIENT_ID = f"subscriber-{uuid.uuid4()}"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Connected to HiveMQ Broker")
        client.subscribe(TOPIC, qos=1)
        print(f"📡 Subscribed to {TOPIC}")
    else:
        print("❌ Connection failed:", rc)

def on_message(client, userdata, msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    payload = msg.payload.decode()

    print(f"\n📥 Packet received at {timestamp}")
    print(f"📌 Topic: {msg.topic}")
    print(f"📨 Raw: {payload}")

    try:
        data = json.loads(payload)
        print("🔍 Parsed:")
        print(f"   🌡 Temp: {data['temperature']} °C")
        print(f"   🧪 pH: {data['ph']}")
        print(f"   🌫 Turbidity: {data['turbidity']} NTU")
    except:
        print("⚠️ Invalid JSON")

client = mqtt.Client(client_id=CLIENT_ID, clean_session=True)
client.username_pw_set(USERNAME, PASSWORD)
client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, keepalive=60)
client.loop_forever()
