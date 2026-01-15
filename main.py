# main.py
import json
import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

logger = logging.getLogger(__name__)


from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import (MetaData, Table, Column, Integer, String, Float, DateTime,
                        create_engine, select, and_)
import sqlalchemy
import databases
from asyncio_mqtt import Client as MQTTClient, MqttError

# ---------------- Configuration ----------------
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "water/+/sensor"      # subscribe to all devices
DB_URL = "sqlite:///./water_monitor_async.db"
# ------------------------------------------------

metadata = MetaData()

readings = Table(
    "readings",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", String, nullable=False, index=True),
    Column("pH", Float, nullable=True),
    Column("turbidity", Float, nullable=True),
    Column("temperature", Float, nullable=True),
    Column("timestamp", DateTime, default=datetime.utcnow, index=True),
)

thresholds = Table(
    "thresholds",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", String, nullable=False, unique=True),
    Column("pH_min", Float, nullable=True),
    Column("pH_max", Float, nullable=True),
    Column("turbidity_max", Float, nullable=True),
    Column("temperature_max", Float, nullable=True),
    Column("updated_at", DateTime, default=datetime.utcnow),
)

alerts = Table(
    "alerts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", String, nullable=False, index=True),
    Column("param", String, nullable=False),
    Column("value", Float, nullable=False),
    Column("threshold", Float, nullable=True),
    Column("message", String, nullable=False),
    Column("timestamp", DateTime, default=datetime.utcnow, index=True),
)

# Create DB file / tables (sync) before using async DB
engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
metadata.create_all(engine)

# Async DB connection (databases)
database = databases.Database(DB_URL)

# ---------------- Pydantic models ----------------
class ReadingIn(BaseModel):
    device_id: str
    pH: Optional[float] = None
    turbidity: Optional[float] = None
    temperature: Optional[float] = None
    timestamp: Optional[datetime] = None

class ThresholdIn(BaseModel):
    pH_min: Optional[float] = None
    pH_max: Optional[float] = None
    turbidity_max: Optional[float] = None
    temperature_max: Optional[float] = None

# ---------------- WebSocket manager ----------------
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        # send JSON message to all connected clients; remove broken connections
        remove = []
        for ws in list(self.active_connections):
            try:
                await ws.send_json(message)
            except Exception:
                remove.append(ws)
        for r in remove:
            self.disconnect(r)

manager = ConnectionManager()

# ---------------- Business logic for reading processing ----------------
async def process_reading(payload: Dict[str, Any]):
    """
    Insert reading into DB, evaluate thresholds, create alerts, and broadcast both reading & alerts.
    payload expected: {device_id, pH, turbidity, temperature, timestamp}
    """
    device = payload.get("device_id", "unknown")
    pH_val = payload.get("pH")
    turb_val = payload.get("turbidity")
    temp_val = payload.get("temperature")
    ts = payload.get("timestamp") or datetime.utcnow()
    if isinstance(ts, str):
        try:
            ts = datetime.fromisoformat(ts)
        except Exception:
            ts = datetime.utcnow()

    # 1) insert reading
    query_ins = readings.insert().values(
        device_id=device,
        pH=pH_val,
        turbidity=turb_val,
        temperature=temp_val,
        timestamp=ts
    )
    await database.execute(query_ins)

    # 2) fetch thresholds for device
    query_thr = thresholds.select().where(thresholds.c.device_id == device)
    thr_row = await database.fetch_one(query_thr)
    created_alerts = []

    if thr_row:
        thr = dict(thr_row)
        # check pH both min & max
        if pH_val is not None:
            pH_min = thr.get("pH_min")
            pH_max = thr.get("pH_max")
            if pH_min is not None and pH_val < pH_min:
                created_alerts.append(("pH", pH_val, pH_min, f"pH below min ({pH_val} < {pH_min})"))
            if pH_max is not None and pH_val > pH_max:
                created_alerts.append(("pH", pH_val, pH_max, f"pH above max ({pH_val} > {pH_max})"))
        # turbidity (only max)
        if turb_val is not None:
            turb_max = thr.get("turbidity_max")
            if turb_max is not None and turb_val > turb_max:
                created_alerts.append(("turbidity", turb_val, turb_max, f"Turbidity above max ({turb_val} > {turb_max})"))
        # temperature (only max)
        if temp_val is not None:
            temp_max = thr.get("temperature_max")
            if temp_max is not None and temp_val > temp_max:
                created_alerts.append(("temperature", temp_val, temp_max, f"Temperature above max ({temp_val} > {temp_max})"))

    # 3) insert alerts & broadcast
    for param, val, thresh, msg in created_alerts:
        q_ins_alert = alerts.insert().values(
            device_id=device,
            param=param,
            value=val,
            threshold=thresh,
            message=msg,
            timestamp=datetime.utcnow()
        )
        await database.execute(q_ins_alert)

        alert_payload = {
            "type": "alert",
            "device_id": device,
            "param": param,
            "value": val,
            "threshold": thresh,
            "message": msg,
            "timestamp": datetime.utcnow().isoformat()
        }
        # broadcast alert
        await manager.broadcast(alert_payload)

    # 4) broadcast reading
    reading_payload = {
        "type": "reading",
        "device_id": device,
        "pH": pH_val,
        "turbidity": turb_val,
        "temperature": temp_val,
        "timestamp": ts.isoformat() if isinstance(ts, datetime) else ts
    }
    await manager.broadcast(reading_payload)


# ---------------- MQTT handler (async) ----------------
async def mqtt_handler():
    """
    Async MQTT client: subscribes to MQTT_TOPIC and processes incoming messages.
    Runs until task is cancelled.
    """
    try:
        logger.info(f"Connecting to MQTT broker {MQTT_BROKER}:{MQTT_PORT} ...")
        async with MQTTClient(MQTT_BROKER, port=MQTT_PORT) as client:
            logger.info("MQTT connected, subscribing to topic: %s", MQTT_TOPIC)
            await client.subscribe(MQTT_TOPIC)
            
            async with client.unfiltered_messages() as messages:
                async for message in messages:
                    try:
                        topic = str(message.topic)
                        payload_raw = message.payload.decode()
                        logger.info("MQTT msg received on topic=%s payload=%s", topic, payload_raw)
                        data = json.loads(payload_raw)
                    except Exception as e:
                        logger.exception("Failed to parse MQTT message: %s", e)
                        continue

                    topic_parts = topic.split("/")
                    device_id = topic_parts[1] if len(topic_parts) >= 2 else "unknown"
                    reading_obj = {
                        "device_id": device_id,
                        "pH": data.get("pH"),
                        "turbidity": data.get("turbidity"),
                        "temperature": data.get("temperature"),
                        "timestamp": data.get("timestamp")
                    }
                    try:
                        await process_reading(reading_obj)
                    except Exception as e:
                        logger.exception("Error processing reading: %s", e)
    
    except asyncio.CancelledError:
        logger.info("MQTT handler cancelled, cleaning up...")
        raise  # Re-raise to properly complete cancellation
    except Exception as e:
        logger.exception("MQTT handler error: %s", e)

# ---------------- FastAPI app & endpoints ----------------
app = FastAPI(title="Async Live Water Quality Monitoring Backend")

# Hold reference to mqtt task
mqtt_task: Optional[asyncio.Task] = None

@app.on_event("startup")
async def startup():
    # connect DB
    await database.connect()
    # start mqtt_handler as background task
    global mqtt_task
    mqtt_task = asyncio.create_task(mqtt_handler())
    logger.info("MQTT task started (async).")

@app.on_event("shutdown")
async def shutdown():
    # stop mqtt task
    global mqtt_task
    
    # Cancel the MQTT task (triggers cleanup in asyncio-mqtt)
    if mqtt_task and not mqtt_task.done():
        mqtt_task.cancel()
        try:
            await mqtt_task
        except asyncio.CancelledError:
            logger.info("MQTT task cancelled successfully")
    
    # disconnect DB
    await database.disconnect()
    logger.info("Shutdown complete.")

# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            # keep connection alive. We don't expect client messages, but accept pings.
            await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ws)
    except Exception:
        manager.disconnect(ws)

# REST endpoints
@app.post("/thresholds/{device_id}")
async def set_thresholds(device_id: str, thr: ThresholdIn):
    now = datetime.utcnow()
    # upsert: try update, if nothing updated, insert
    q_update = thresholds.update().where(thresholds.c.device_id == device_id).values(
        pH_min=thr.pH_min,
        pH_max=thr.pH_max,
        turbidity_max=thr.turbidity_max,
        temperature_max=thr.temperature_max,
        updated_at=now
    )
    result = await database.execute(q_update)  # returns lastrowid for insert, 0 or None for update in some backends
    # We cannot rely on execute return to know if update affected row; do a select
    row = await database.fetch_one(select([thresholds]).where(thresholds.c.device_id == device_id))
    if not row:
        q_ins = thresholds.insert().values(
            device_id=device_id,
            pH_min=thr.pH_min,
            pH_max=thr.pH_max,
            turbidity_max=thr.turbidity_max,
            temperature_max=thr.temperature_max,
            updated_at=now
        )
        await database.execute(q_ins)
    return JSONResponse({"status": "ok"})

@app.get("/thresholds/{device_id}")
async def get_thresholds(device_id: str):
    row = await database.fetch_one(select([thresholds]).where(thresholds.c.device_id == device_id))
    if not row:
        raise HTTPException(status_code=404, detail="thresholds not set for device")
    return dict(row)

@app.get("/latest/{device_id}")
async def get_latest(device_id: str):
    q = select([readings]).where(readings.c.device_id == device_id).order_by(readings.c.timestamp.desc()).limit(1)
    row = await database.fetch_one(q)
    if not row:
        raise HTTPException(status_code=404, detail="no readings for device")
    return dict(row)

@app.get("/history/{device_id}")
async def get_history(device_id: str, limit: int = 200, from_ts: Optional[str] = None, to_ts: Optional[str] = None):
    q = select([readings]).where(readings.c.device_id == device_id)
    if from_ts:
        q = q.where(readings.c.timestamp >= datetime.fromisoformat(from_ts))
    if to_ts:
        q = q.where(readings.c.timestamp <= datetime.fromisoformat(to_ts))
    q = q.order_by(readings.c.timestamp.desc()).limit(limit)
    rows = await database.fetch_all(q)
    return [dict(r) for r in rows]

@app.get("/alerts/{device_id}")
async def get_alerts(device_id: str, limit: int = 100):
    q = select([alerts]).where(alerts.c.device_id == device_id).order_by(alerts.c.timestamp.desc()).limit(limit)
    rows = await database.fetch_all(q)
    return [dict(r) for r in rows]