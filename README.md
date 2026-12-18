# GridWatch – Real-Time Energy Monitoring System

## Overview

GridWatch is a real-time electricity monitoring and analytics system designed to track energy consumption across multiple buildings and electricity meters.

The system uses Apache Kafka for real-time data streaming and Apache Spark for stream processing and analytics. A FastAPI backend handles processed data, while a React dashboard provides live visualization of electricity consumption and anomalies.

## Features

- **Real-Time Data Simulation:** Generates electricity meter readings using Python.
- **Data Streaming:** Apache Kafka handles continuous streaming of meter readings.
- **Stream Processing:** Apache Spark Structured Streaming processes incoming data.
- **Consumption Analytics:** Calculates building-wise electricity consumption statistics.
- **Anomaly Detection:** Identifies unusual electricity consumption patterns.
- **Backend API:** FastAPI manages communication and processed data.
- **Database Storage:** Stores processed readings for analysis.
- **Live Dashboard:** React dashboard displays real-time energy monitoring information.

## Architecture

```text
Electricity Meter Simulator
          |
          v
      Python Producer
          |
          v
     Apache Kafka
    (meter-readings)
          |
          v
 Apache Spark Streaming
          |
          v
  Data Processing &
  Anomaly Detection
          |
          v
     FastAPI Backend
          |
          v
       Database
          |
          v
    React Dashboard
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Data Streaming | Apache Kafka |
| Stream Processing | Apache Spark |
| Backend | FastAPI |
| Frontend | React.js |
| Build Tool | Vite |
| Database | SQLite |
| Version Control | Git & GitHub |

## Project Structure

```text
GridWatch/
│
├── backend/
│   └── main.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── producer/
│   ├── main.py
│   ├── kafka_producer.py
│   └── meter_simulator.py
│
├── spark_processor/
│   ├── stream_processor.py
│   └── stream_processor_backup.py
│
├── .gitignore
└── README.md
```

## Prerequisites

Make sure the following are installed:

- Python 3
- Java
- Apache Kafka
- Apache Spark
- Node.js and npm

## Running the Project

Start the required services in separate terminals.

### 1. Start the Kafka Broker

Start your Kafka broker in KRaft mode and ensure it is accessible at `localhost:9092`.

Ensure the `meter-readings` topic exists.

### 2. Start the Python Producer

```bash
cd ~/GridWatch
source venv/bin/activate
python producer/main.py
```

### 3. Start the Spark Processor

```bash
cd ~/GridWatch

spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.7 spark_processor/stream_processor.py
```

### 4. Start the FastAPI Backend

```bash
cd ~/GridWatch
source venv/bin/activate
uvicorn backend.main:app --reload
```

Backend documentation:

http://localhost:8000/docs

### 5. Start the React Frontend

```bash
cd ~/GridWatch/frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

## Data Flow

1. The Python simulator generates electricity meter readings.
2. The producer publishes readings to the Kafka topic.
3. Spark consumes and processes incoming Kafka messages.
4. Spark performs consumption analysis and anomaly detection.
5. The backend receives and stores processed information.
6. The React dashboard displays updated monitoring information.

## Learning Outcomes

Through this project, I explored:

- Real-time data engineering pipelines.
- Apache Kafka and event streaming.
- Apache Spark Structured Streaming.
- Distributed data processing concepts.
- REST API development using FastAPI.
- Frontend and backend integration.
- Real-time data visualization.

## Future Improvements

- Historical energy consumption analysis.
- Advanced anomaly detection techniques.
- Energy usage prediction using Machine Learning.
- Alerts for abnormal electricity consumption.
- Cloud deployment and scalability improvements.

---

**GridWatch – Making Energy Consumption Visible in Real Time.**
