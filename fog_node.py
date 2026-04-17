import time
import requests
from flask import Flask, request, jsonify
import threading

app = Flask(__name__)

# Cloud Backend URL (We'll mock this for now, or use AWS API Gateway later)
CLOUD_BACKEND_URL = "http://127.0.0.1:8000/api/ingest"

# Storage
truck_data = {}
BATCH_INTERVAL = 10 # seconds

def aggregate_and_dispatch():
    while True:
        time.sleep(BATCH_INTERVAL)
        dispatch_batch()

def dispatch_batch():
    # Take currently collected data, average it, and send to cloud
    payload = []
    
    for truck_id, data_list in truck_data.items():
        if not data_list:
            continue
            
        temps = [d['sensors']['temperature'] for d in data_list]
        hums = [d['sensors']['humidity'] for d in data_list]
        
        avg_temp = round(sum(temps) / len(temps), 2)
        avg_hum = round(sum(hums) / len(hums), 2)
        
        # We assume the latest GPS is the current one
        latest_gps = data_list[-1]['sensors']['gps']
        
        payload.append({
            "truck_id": truck_id,
            "type": "batch_update",
            "timestamp": time.time(),
            "avg_temperature": avg_temp,
            "avg_humidity": avg_hum,
            "latest_gps": latest_gps
        })
        
        # Clear the list
        truck_data[truck_id] = []
        
    if payload:
        print(f"Fog Node: Dispatching normal batch update with {len(payload)} trucks.")
        send_to_cloud(payload)

def dispatch_alert(truck_id, raw_data, reason):
    alert_payload = {
        "truck_id": truck_id,
        "type": "alert",
        "reason": reason,
        "timestamp": time.time(),
        "raw_data": raw_data
    }
    print(f"!!! CRITICAL ALERT: {reason} for {truck_id} !!!")
    send_to_cloud([alert_payload])

def send_to_cloud(payload):
    try:
        # We will use a mock URL until AWS is set up
        response = requests.post(CLOUD_BACKEND_URL, json={"records": payload}, timeout=2)
        print(f"Cloud dispatch status: {response.status_code}")
    except Exception as e:
        print("Warning: Cloud backend unreachable. Buffering internally (not implemented yet).")

@app.route('/api/sensor_data', methods=['POST'])
def receive_data():
    data = request.json
    truck_id = data.get('truck_id')
    
    if not truck_id:
        return jsonify({"error": "Missing truck_id"}), 400
        
    if truck_id not in truck_data:
        truck_data[truck_id] = []
        
    truck_data[truck_id].append(data)
    
    # Edge Processing: Look for anomalies instantly
    sensors = data.get('sensors', {})
    temp = sensors.get('temperature')
    shock = sensors.get('shock_detected')
    
    # Rule 1: Shock
    if shock:
        dispatch_alert(truck_id, data, "Shock Detected")
        
    # Rule 2: Temp Out of Bounds (acceptable is 2 to 8 Celsius)
    if temp is not None and (temp < 2.0 or temp > 8.0):
        dispatch_alert(truck_id, data, f"Temperature Out of Bounds: {temp}C")
        
    return jsonify({"status": "received"}), 200

if __name__ == '__main__':
    # Start the background aggregation thread
    agg_thread = threading.Thread(target=aggregate_and_dispatch, daemon=True)
    agg_thread.start()
    
    print("Starting Fog Node on port 5000...")
    app.run(host='0.0.0.0', port=5000, debug=False)
