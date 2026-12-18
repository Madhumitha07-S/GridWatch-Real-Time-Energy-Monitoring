import json
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)

def send_reading(reading):
    producer.send("meter-readings", value=reading)
    producer.flush()
    print("Sent to Kafka:", reading)


if __name__ == "__main__":
    test_reading = {
        "meter_id": "MTR001",
        "building_id": "BLD001",
        "voltage": 230.5,
        "current": 10.2,
        "power_consumption": 2.351,
        "timestamp": "2026-12-18T10:30:00+00:00"
    }

    send_reading(test_reading)
    producer.close()
