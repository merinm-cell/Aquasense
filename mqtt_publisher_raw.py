import paho.mqtt.client as mqtt
import ssl
import time

BROKER = "ebbf414776ce4af5aeb9814108d073e4.s1.eu.hivemq.cloud"
PORT = 8883
USERNAME = "merinprakash408"
PASSWORD = "Cerin&dora@4002"
TOPIC = "water/quality/data"

client = mqtt.Client()
client.username_pw_set(USERNAME, PASSWORD)
client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)

client.connect(BROKER, PORT)
client.loop_start()

print("🚀 Publishing raw sensor data...")

while True:
    payload = "H-25.00\nT-50.00\nph-7.0"
    client.publish(TOPIC, payload, qos=1)
    print("📤 Sent:\n", payload)
    time.sleep(3)
