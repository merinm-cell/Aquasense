import paho.mqtt.client as mqtt
import ssl
from flask import Flask, jsonify, render_template

# ===============================
# HiveMQ Configuration
# ===============================
BROKER = "ebbf414776ce4af5aeb9814108d073e4.s1.eu.hivemq.cloud"
PORT = 8883
USERNAME = "merinprakash408"
PASSWORD = "Cerin&dora@4002"
TOPIC = "water/quality/data"

# ===============================
# Flask App
# ===============================
app = Flask(__name__)

latest_data = {
    "temperature": "--",
    "turbidity": "--",
    "ph": "--"
}

# ===============================
# MQTT Callbacks
# ===============================
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Connected to HiveMQ")
        client.subscribe(TOPIC, qos=1)
    else:
        print("❌ MQTT connection failed:", rc)

def on_message(client, userdata, msg):
    global latest_data
    payload = msg.payload.decode()
    print("📥 Raw MQTT:", payload)

    try:
        # Example: H-25.00,T-50.00,P-07.00
        parts = payload.split(",")

        for part in parts:
            if part.startswith("H-"):
                latest_data["temperature"] = float(part.replace("H-", ""))
            elif part.startswith("T-"):
                latest_data["turbidity"] = float(part.replace("T-", ""))
            elif part.startswith("P-"):
                latest_data["ph"] = float(part.replace("P-", ""))

        print("✅ Parsed:", latest_data)

    except Exception as e:
        print("❌ Parsing error:", e)

# ===============================
# MQTT Client Setup
# ===============================
mqtt_client = mqtt.Client()
mqtt_client.username_pw_set(USERNAME, PASSWORD)
mqtt_client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)

mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

mqtt_client.connect(BROKER, PORT)
mqtt_client.loop_start()

# ===============================
# Flask Routes
# ===============================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/data")
def api_data():
    return jsonify(latest_data)

# ===============================
# Run Server
# ===============================
if __name__ == "__main__":
    print("🚀 Server running at http://127.0.0.1:5000")
    app.run(debug=True)
