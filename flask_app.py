# Aroha Tawiri, 22013041

from flask import Flask, jsonify, render_template, request
from sense_emu import SenseHat
import sqlite3
import json

sense = SenseHat()
app = Flask(__name__)

# File to store warning threshold values
THRESHOLD_FILE = 'thresholds.json'

# Load warning thresholds from the JSON file
def load_thresholds():
    with open(THRESHOLD_FILE, 'r') as file:
        return json.load(file)

# Save updated threshold values to the JSON file
def save_thresholds(data):
    with open(THRESHOLD_FILE, 'w') as file:
        json.dump(data, file)
        
# Retrieve the latest sensor reading from the database
def get_latest_data():
    conn = sqlite3.connect('environment_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, temperature, humidity, pressure FROM environment ORDER BY id DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "timestamp": row[0],
            "temperature": row[1],
            "humidity": row[2],
            "pressure": row[3]
        }
    else:
        return {
            "timestamp": "No data",
            "temperature": None,
            "humidity": None,
            "pressure": None
        }

# Main data route that returns current sensor values and warning messages
@app.route('/data')
def data():
    thresholds = load_thresholds()

    try:
        # Retrieve the last 3 readings for trend detection and forecasting
        conn = sqlite3.connect('environment_data.db')
        cursor = conn.cursor()
        cursor.execute("SELECT timestamp, temperature, humidity, pressure FROM environment ORDER BY id DESC LIMIT 3")
        rows = cursor.fetchall()
        conn.close()
    except Exception as e:
        print("Database error:", e)
        return jsonify({"error": "Database access failed"}), 500

    warnings = []

    if not rows:
        return jsonify({"error": "No data available"}), 500

    latest = rows[0]
    prev = rows[1] if len(rows) > 1 else latest

    timestamp, temperature, humidity, pressure = latest

    # Threshold comparison for warnings
    if temperature > thresholds["temperature"]["max"]:
        warnings.append("Temperature too high!")
    elif temperature < thresholds["temperature"]["min"]:
        warnings.append("Temperature too low!")

    if humidity > thresholds["humidity"]["max"]:
        warnings.append("Humidity too high!")
    elif humidity < thresholds["humidity"]["min"]:
        warnings.append("Humidity too low!")

    if pressure > thresholds["pressure"]["max"]:
        warnings.append("Pressure too high!")
    elif pressure < thresholds["pressure"]["min"]:
        warnings.append("Pressure too low!")

    # Detect sudden temperature change (spike or drop)
    temp_change = abs(latest[1] - prev[1])
    if temp_change >= 2.0:
        warnings.append("Sudden temp change!")

    # Get the last 3 temperature readings
    temps = [row[1] for row in rows]
    
    # Check for consistent upward/downward trend
    if len(temps) >= 3:
        if temps == sorted(temps):
            warnings.append("Temp rising")
        elif temps == sorted(temps, reverse=True):
            warnings.append("Temp dropping")
            
    # Predict future temperature based on trend
    t1, t2, t3 = temps[2], temps[1], temps[0]  # oldest to newest
    temp_slope = (t3 - t2) + (t2 - t1)  # Total change over 2 intervals
    projected = t3 + (temp_slope / 2)  # Predict next value (average trend)

    # Predictive warning if trend looks dangerous
    if projected > thresholds["temperature"]["max"]:
        warnings.append("Temp may exceed max soon!")
    elif projected < thresholds["temperature"]["min"]:
        warnings.append("Temp may drop below min soon!")

     # Display warnings on the Sense HAT LED matrix
    if warnings:
        combined_warning = " | ".join(warnings[:2])  # Limit to first two messages
        sense.show_message(combined_warning, text_colour=[255, 0, 0])  # Red text
    else:
        sense.clear()

    # Return latest data and warnings as JSON
    return jsonify({
        "timestamp": timestamp,
        "temperature": round(temperature, 2),
        "humidity": round(humidity, 2),
        "pressure": round(pressure, 2),
        "warnings": warnings
    })

# Home route that serves the dashboard HTML
@app.route('/')
def home():
    return render_template('dashboard.html')  

# Return last 20 temperature readings for the chart
@app.route('/history')
def history():
    conn = sqlite3.connect('environment_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, temperature FROM environment ORDER BY id DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()
    
    # Extract time (HH:MM) and temperature, reverse for chronological order
    data = {
        "labels": [row[0].split(' ')[1][:5] for row in rows][::-1],
        "values": [row[1] for row in rows][::-1]
    }
    return jsonify(data)

# API route to return current threshold values
@app.route('/get-thresholds')
def get_thresholds():
    return jsonify(load_thresholds())

# API route to save updated threshold values
@app.route('/save-thresholds', methods=['POST'])
def save_thresholds_route():
    data = request.get_json()
    print("Thresholds updated by user:", data) # Simulated audit log
    save_thresholds(data)
    return jsonify(success=True)

# Run the Flask server in debug mode
if __name__ == '__main__':
    app.run(debug=True)
