from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3

app = FastAPI()

# Allow React frontend to access backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    return sqlite3.connect("sensor_data.db", check_same_thread=False)

@app.get("/")
def root():
    return {"message": "AquaSense Backend Running"}

@app.get("/latest")
def get_latest_data():
    db = get_db()
    cur = db.cursor()

    cur.execute("""
    SELECT device_id, ph, temperature, turbidity, timestamp
    FROM readings
    ORDER BY timestamp DESC
    LIMIT 1
    """)

    row = cur.fetchone()
    db.close()

    if row:
        return {
            "device_id": row[0],
            "ph": row[1],
            "temperature": row[2],
            "turbidity": row[3],
            "timestamp": row[4]
        }
    return {}
