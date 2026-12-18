import random
import time
import json
from datetime import datetime, timezone

meters = [
    {"meter_id": "MTR001", "building_id": "BLD001"},
    {"meter_id": "MTR002", "building_id": "BLD001"},
    {"meter_id": "MTR003", "building_id": "BLD002"},
    {"meter_id": "MTR004", "building_id": "BLD002"},
    {"meter_id": "MTR005", "building_id": "BLD003"}
]

def generate_reading(meter):
    voltage = round(random.uniform(220, 240), 2)
    current = round(random.uniform(2, 15), 2)

    power = round((voltage * current) / 1000, 3)

    # Occasionally simulate unusually high consumption
    if random.random() < 0.05:
        power = round(random.uniform(4, 8), 3)

    reading = {
        "meter_id": meter["meter_id"],
        "building_id": meter["building_id"],
        "voltage": voltage,
        "current": current,
        "power_consumption": power,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    return reading


if __name__ == "__main__":
    print("GridWatch Smart Meter Simulator Started")

    while True:
        for meter in meters:
            reading = generate_reading(meter)

            print(json.dumps(reading))

            time.sleep(1)
