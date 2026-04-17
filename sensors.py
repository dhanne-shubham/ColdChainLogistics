import time
import random
import requests
import json
import threading

FOG_NODE_URL = "http://127.0.0.1:5000/api/sensor_data"
SENSOR_INTERVAL = 2  # send every 2 seconds

def generate_sensor_data(truck_id):
    # Simulate a cold chain truck
    # Normal vaccine temp is 2 to 8 Celsius
    base_temp = 5.0
    
    # Introduce some wandering
    temp_variation = random.uniform(-4, 4)
    temperature = round(base_temp + temp_variation, 2)
    
    humidity = round(random.uniform(40.0, 60.0), 2)
    
    # Rare shock event
    shock = random.random() < 0.05
    
    # Wandering GPS starting roughly in London
    lat = round(51.5074 + random.uniform(-0.1, 0.1), 4)
    lng = round(-0.1278 + random.uniform(-0.1, 0.1), 4)
    
    return {
        "truck_id": truck_id,
        "timestamp": time.time(),
        "sensors": {
            "temperature": temperature,
            "humidity": humidity,
            "shock_detected": shock,
            "gps": {"lat": lat, "lng": lng}
        }
    }

def run_truck(truck_id):
    print(f"[{truck_id}] Starting sensor simulation...")
    while True:
        data = generate_sensor_data(truck_id)
        try:
            response = requests.post(FOG_NODE_URL, json=data, timeout=1)
            print(f"[{truck_id}] Sent data. Temp: {data['sensors']['temperature']}C. Status: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"[{truck_id}] Warning: Fog node unreachable.")
        time.sleep(SENSOR_INTERVAL)

if __name__ == "__main__":
    # Simulate 3 trucks
    trucks = ["TRUCK-001", "TRUCK-002", "TRUCK-003"]
    threads = []
    
    for t_id in trucks:
        thread = threading.Thread(target=run_truck, args=(t_id,), daemon=True)
        thread.start()
        threads.append(thread)
        time.sleep(0.5) # stagger starts
        
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping sensors.")
