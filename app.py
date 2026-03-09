from flask import Flask, render_template, request, jsonify
import requests
import sqlite3
from datetime import datetime

app = Flask(__name__)

API_KEY = "6174e6fb8ace5b3bf93dede724c0ffa0"
DB_NAME = "weather.db"


# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS weather_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT,
            temperature REAL,
            feels_like REAL,
            min_temp REAL,
            max_temp REAL,
            aqi INTEGER,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_to_db(city, temp, feels, min_t, max_t, aqi):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO weather_data 
        (city, temperature, feels_like, min_temp, max_temp, aqi, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (city, temp, feels, min_t, max_t, aqi, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()


# ---------- ROUTES ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/get_weather")
def get_weather():
    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City name required"})

    try:
        # Geocoding
        geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={API_KEY}"
        geo_data = requests.get(geo_url, timeout=10).json()
        if not geo_data:
            return jsonify({"error": "City not found"})

        lat, lon = geo_data[0]["lat"], geo_data[0]["lon"]

        # Current Weather
        current_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
        current = requests.get(current_url, timeout=10).json()

        # Forecast
        forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
        forecast = requests.get(forecast_url, timeout=10).json()

        temps, times = [], []
        for item in forecast["list"][:8]:
            temps.append(item["main"]["temp"])
            times.append(item["dt_txt"][11:16])

        # Air Quality
        air_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"
        air = requests.get(air_url, timeout=10).json()
        aqi = air["list"][0]["main"]["aqi"]

        # Save to DB
        save_to_db(
            city,
            current["main"]["temp"],
            current["main"]["feels_like"],
            current["main"]["temp_min"],
            current["main"]["temp_max"],
            aqi
        )

        return jsonify({
            "current_temp": current["main"]["temp"],
            "feels_like": current["main"]["feels_like"],
            "min_temp": current["main"]["temp_min"],
            "max_temp": current["main"]["temp_max"],
            "pred_3h": temps[1],
            "pred_6h": temps[2],
            "temps": temps,
            "times": times,
            "aqi": aqi
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
