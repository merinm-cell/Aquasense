import sqlite3

db = sqlite3.connect("sensor_data.db")
cur = db.cursor()

cur.execute("""
SELECT device_id, ph, temperature, turbidity, timestamp
FROM readings
ORDER BY timestamp DESC
LIMIT 10
""")

rows = cur.fetchall()

for row in rows:
    print(row)

db.close()
