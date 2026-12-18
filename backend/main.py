from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3
from typing import List

app = FastAPI(title="GridWatch API")

DATABASE = "backend/gridwatch.db"


# 1. Connect to SQLite database
def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# 2. Create database table
def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meter_id TEXT,
            building_id TEXT,
            voltage REAL,
            current REAL,
            power_consumption REAL,
            timestamp TEXT,
            status TEXT,
            UNIQUE(meter_id, timestamp)
        )
    """)

    connection.commit()
    connection.close()


create_tables()


# 3. Define incoming reading structure
class Reading(BaseModel):
    meter_id: str
    building_id: str
    voltage: float
    current: float
    power_consumption: float
    timestamp: str


# 4. Welcome endpoint
@app.get("/")
def home():
    return {"message": "Welcome to GridWatch API"}


# 5. Receive readings from Spark
@app.post("/ingest")
def ingest_readings(readings: List[Reading]):

    connection = get_connection()
    cursor = connection.cursor()

    inserted = 0

    for reading in readings:

        status = (
            "HIGH CONSUMPTION ALERT"
            if reading.power_consumption > 5.0
            else "NORMAL"
        )

        cursor.execute("""
            INSERT OR IGNORE INTO readings (
                meter_id,
                building_id,
                voltage,
                current,
                power_consumption,
                timestamp,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            reading.meter_id,
            reading.building_id,
            reading.voltage,
            reading.current,
            reading.power_consumption,
            reading.timestamp,
            status
        ))

        inserted += cursor.rowcount

    connection.commit()
    connection.close()

    return {
        "message": "Readings processed successfully",
        "received": len(readings),
        "inserted": inserted
    }


# 6. Get recent readings
@app.get("/readings")
def get_readings():

    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM readings
        ORDER BY timestamp DESC
        LIMIT 100
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]


# 7. Get active alerts
@app.get("/alerts")
def get_alerts():

    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM readings
        WHERE status = 'HIGH CONSUMPTION ALERT'
        ORDER BY timestamp DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]


# 8. Building-wise analytics
@app.get("/analytics/buildings")
def building_analytics():

    connection = get_connection()

    rows = connection.execute("""
        SELECT
            building_id,
            ROUND(AVG(power_consumption), 3) AS average_consumption,
            COUNT(*) AS total_readings,
            MAX(power_consumption) AS peak_consumption
        FROM readings
        GROUP BY building_id
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]
