# Aroha Tawiri, 22013041
# Smart Environment Monitoring System - Data Logger
# This script collects temperature, humidity, and pressure from the Sense HAT emulator every minute,
# and stores it in an SQLite database called environment_data.db.

import sqlite3
import time
from datetime import datetime
from sense_emu import SenseHat  

# Connect to (or create) the database file
conn = sqlite3.connect('environment_data.db')
cursor = conn.cursor()

# Create a table to store sensor readings if it doesn't already exist
cursor.execute('''
    CREATE TABLE IF NOT EXISTS environment (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        temperature REAL,
        humidity REAL,
        pressure REAL
    )
''')
conn.commit()

# Initialize Sense HAT emulator
sense = SenseHat()
print("Starting environment data logging... Press Ctrl+C to stop.")

try:
    while True:
        # Read sensor values from the emulator
        temperature = round(sense.get_temperature(), 2)
        humidity = round(sense.get_humidity(), 2)
        pressure = round(sense.get_pressure(), 2)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Insert new row into the environment table
        cursor.execute('''
            INSERT INTO environment (timestamp, temperature, humidity, pressure)
            VALUES (?, ?, ?, ?)
        ''', (timestamp, temperature, humidity, pressure))

        # Commit changes to the database
        conn.commit()
        
        # Print the latest reading to the terminal
        print(f"{timestamp} | Temp: {temperature} deg C | Humidity: {humidity}% | Pressure: {pressure} hPa")
        
        # Wait for 60 seconds before taking the next reading
        time.sleep(60)

except KeyboardInterrupt:
    # Stop the script safely if user presses Ctrl+C
    print("Logging stopped.")
    conn.close()