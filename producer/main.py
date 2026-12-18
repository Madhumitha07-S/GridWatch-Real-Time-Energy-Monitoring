import time
from meter_simulator import meters, generate_reading
from kafka_producer import producer, send_reading


if __name__ == "__main__":
    print("GridWatch Live Data Pipeline Started")

    try:
        while True:
            for meter in meters:
                reading = generate_reading(meter)
                send_reading(reading)
                time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping GridWatch data pipeline...")

    finally:
        producer.close()
        print("Kafka connection closed.")
