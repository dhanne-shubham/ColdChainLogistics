import os
import time
import sqlite3
import threading
import queue
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
# Enable CORS so the Dashboard can fetch data locally
CORS(app)

DB_PATH = 'cloud_data.db'

# Simulating AWS SQS Message Queue
sqs_queue = queue.Queue()

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Simulating DynamoDB Telemetry Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            truck_id TEXT,
            timestamp REAL,
            avg_temperature REAL,
            avg_humidity REAL,
            lat REAL,
            lng REAL
        )
    ''')
    # Simulating DynamoDB Alerts Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            truck_id TEXT,
            timestamp REAL,
            reason TEXT,
            raw_data TEXT
        )
    ''')
    conn.commit()
    conn.close()

def lambda_worker():
    """Simulates AWS Lambda pulling from SQS and writing to DynamoDB"""
    print("Cloud: Started Serverless Worker (Simulated Lambda)")
    while True:
        try:
            # Wait for message from queue
            items = sqs_queue.get(block=True)
            
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Process payloads
            for item in items:
                if item.get("type") == "batch_update":
                    cursor.execute('''
                        INSERT INTO telemetry (truck_id, timestamp, avg_temperature, avg_humidity, lat, lng)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        item.get("truck_id"),
                        item.get("timestamp"),
                        item.get("avg_temperature"),
                        item.get("avg_humidity"),
                        item.get("latest_gps", {}).get("lat", 0.0),
                        item.get("latest_gps", {}).get("lng", 0.0)
                    ))
                    print(f"Cloud (Lambda): Processed telemetry for {item.get('truck_id')}")
                    
                elif item.get("type") == "alert":
                    cursor.execute('''
                        INSERT INTO alerts (truck_id, timestamp, reason, raw_data)
                        VALUES (?, ?, ?, ?)
                    ''', (
                        item.get("truck_id"),
                        item.get("timestamp"),
                        item.get("reason"),
                        str(item.get("raw_data"))
                    ))
                    print(f"Cloud (Lambda): Processed ALERT for {item.get('truck_id')} -> {item.get('reason')}")
                    
            conn.commit()
            conn.close()
            sqs_queue.task_done()
        except Exception as e:
            print(f"Cloud (Lambda) Error: {e}")

@app.route('/api/ingest', methods=['POST'])
def api_gateway():
    """Simulates AWS API Gateway receiving REST calls from Fog Node"""
    payload = request.json
    records = payload.get("records", [])
    
    # Push batch directly to SQS Simulator
    sqs_queue.put(records)
    
    return jsonify({"status": "Queued in SQS"}), 202

@app.route('/api/dashboard/data', methods=['GET'])
def get_dashboard_data():
    """Endpoint for the Web Dashboard to retrieve the latest data"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get latest telemetry per truck
    cursor.execute('''
        SELECT truck_id, avg_temperature, avg_humidity, lat, lng, timestamp
        FROM telemetry
        WHERE id IN (
            SELECT MAX(id) FROM telemetry GROUP BY truck_id
        )
    ''')
    telemetry = []
    for row in cursor.fetchall():
        telemetry.append({
            "truck_id": row[0],
            "temperature": row[1],
            "humidity": row[2],
            "lat": row[3],
            "lng": row[4],
            "timestamp": row[5]
        })
        
    # Get recent alerts (last 10)
    cursor.execute('''
        SELECT truck_id, timestamp, reason FROM alerts ORDER BY timestamp DESC LIMIT 10
    ''')
    alerts = []
    for row in cursor.fetchall():
        alerts.append({
            "truck_id": row[0],
            "timestamp": row[1],
            "reason": row[2]
        })
        
    conn.close()
    return jsonify({
        "telemetry": telemetry,
        "alerts": alerts
    }), 200

if __name__ == '__main__':
    init_db()
    
    # Start the AWS Lambda Simulator Thread
    lambda_thread = threading.Thread(target=lambda_worker, daemon=True)
    lambda_thread.start()
    
    print("Starting Mock Cloud Layer on port 8000...")
    app.run(host='0.0.0.0', port=8000, debug=False)
