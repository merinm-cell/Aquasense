import sqlite3

db = sqlite3.connect("sensor_data.db")
cur = db.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id TEXT,
    pH REAL,
    turbidity REAL,
    temperature REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

db.commit()
db.close()

print("✅ Table 'readings' created successfully")
