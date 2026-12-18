import json
import requests

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    from_json,
    avg,
    count,
    when,
    lit
)
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
    TimestampType
)


# 1. Create Spark session
spark = SparkSession.builder \
    .appName("GridWatch") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")


# 2. Define incoming meter reading structure
schema = StructType([
    StructField("meter_id", StringType(), True),
    StructField("building_id", StringType(), True),
    StructField("voltage", DoubleType(), True),
    StructField("current", DoubleType(), True),
    StructField("power_consumption", DoubleType(), True),
    StructField("timestamp", TimestampType(), True)
])


# 3. Read data from Kafka
kafka_stream = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "localhost:9092") \
    .option("subscribe", "meter-readings") \
    .option("startingOffsets", "latest") \
    .load()


# 4. Convert Kafka messages into JSON
json_stream = kafka_stream.select(
    col("value").cast("string").alias("json_data")
)


# 5. Parse JSON into structured columns
parsed_stream = json_stream.select(
    from_json(col("json_data"), schema).alias("data")
).select("data.*")


# 6. Process every incoming micro-batch
def process_batch(batch_df, batch_id):

    if batch_df.isEmpty():
        return

    print(f"\n========== BATCH {batch_id} ==========")

    # A. Building-wise analytics
    print("\nBUILDING CONSUMPTION ANALYSIS")

    building_stats = batch_df.groupBy("building_id").agg(
        avg("power_consumption").alias("average_consumption"),
        count("*").alias("total_readings")
    )

    building_stats.show(truncate=False)

    # B. Detect unusual meter readings
    print("\nMETER-WISE ANOMALY DETECTION")

    meter_status = batch_df.withColumn(
        "status",
        when(
            col("power_consumption") > 5.0,
            lit("HIGH CONSUMPTION ALERT")
        ).otherwise(
            lit("NORMAL")
        )
    )

    meter_status.select(
        "meter_id",
        "building_id",
        "power_consumption",
        "status"
    ).show(truncate=False)

    # C. Display active alerts
    print("\nACTIVE ALERTS")

    active_alerts = meter_status.filter(
        col("power_consumption") > 5.0
    )

    active_alerts.select(
        "meter_id",
        "building_id",
        "power_consumption",
        "timestamp"
    ).show(truncate=False)

    # D. Send readings to FastAPI
    print("\nSENDING DATA TO FASTAPI")

    records = [
        json.loads(record)
        for record in meter_status.toJSON().collect()
    ]

    try:
        response = requests.post(
            "http://localhost:8000/ingest",
            json=records,
            timeout=10
        )

        response.raise_for_status()

        print("FastAPI Response:", response.json())

    except requests.RequestException as error:
        print("FastAPI Connection Error:", error)


# 7. Start Spark Structured Streaming
query = parsed_stream.writeStream \
    .foreachBatch(process_batch) \
    .option(
        "checkpointLocation",
        "/home/madhumitha/GridWatch/spark_processor/api_checkpoint"
    ) \
    .start()


# 8. Keep streaming application running
query.awaitTermination()
