import sqlite3

db = sqlite3.connect("sensor_data.db")
cur = db.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
print(cur.fetchall())

db.close()
