import paho.mqtt.client as mqtt
import ssl

BROKER = "ebbf414776ce4af5aeb9814108d073e4.s1.eu.hivemq.cloud"
PORT = 8883
USERNAME = "merinprakash408"
PASSWORD = "Cerin&dora@4002"
TOPIC = "water/quality/data"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Connected to HiveMQ")
        client.subscribe(TOPIC)
    else:
        print("❌ Connection failed:", rc)

def on_message(client, userdata, msg):
    print("📥 Received:", msg.payload.decode())

client = mqtt.Client()
client.username_pw_set(USERNAME, PASSWORD)
client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT)
client.loop_forever()
