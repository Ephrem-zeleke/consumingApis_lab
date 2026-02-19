import os
import requests
import logging
from datetime import datetime
from zoneinfo import ZoneInfo  # Python 3.9+


# Configuration


LAT = 44.97
LON = -93.26
UNITS = "imperial"  # change to "imperial" for Fahrenheit
TIMEZONE = "America/Chicago"  # Minneapolis local time

# Setup logging (developer messages)
logging.basicConfig(
    filename="weather.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# Get API Key Safely


try:
    API_KEY = os.environ["WEATHER_KEY"]
except KeyError:
    logging.error("Environment variable WEATHER_KEY not set.")
    print("Error: WEATHER_KEY environment variable not set.")
    exit(1)


# Build Request URL


URL = (
    f"https://api.openweathermap.org/data/2.5/forecast"
    f"?lat={LAT}&lon={LON}&units={UNITS}&appid={API_KEY}"
)


# Fetch Weather Data


try:
    logging.info("Requesting weather data from OpenWeather API.")
    response = requests.get(URL, timeout=10)
    response.raise_for_status()
    weather_data = response.json()
except requests.exceptions.Timeout:
    logging.error("Request timed out.")
    print("Error: The weather service is taking too long to respond.")
    exit(1)
except requests.exceptions.RequestException as e:
    logging.error(f"Request failed: {e}")
    print("Error: Unable to retrieve weather data.")
    exit(1)


# Validate Response


if "list" not in weather_data:
    logging.error("Unexpected JSON structure received.")
    print("Error: Unexpected response from weather service.")
    exit(1)


# Print Forecast

# i used chatgpt to make the output looks more professional
#formatting to make the output in the table form
unit_symbol = "°C" if UNITS == "metric" else "°F"
wind_unit = "m/s" if UNITS == "metric" else "mph"
local_tz = ZoneInfo(TIMEZONE)

print("\n5-Day Weather Forecast for Minneapolis\n")
print(f"{'Date':<12} {'Time':<8} {'Weather':<20} {'Wind':<8}")
print("-" * 65)

for entry in weather_data["list"]:
    try:
        timestamp = entry["dt"]
        temp = entry["main"]["temp"]
        description = entry["weather"][0]["description"]
        wind_speed = entry["wind"]["speed"]

        # Convert UTC timestamp to Minneapolis time
        dt_local = datetime.fromtimestamp(timestamp, tz=local_tz)

        date_str = dt_local.strftime("%Y-%m-%d")
        time_str = dt_local.strftime("%I:%M:%p")

        print(f"{date_str:<12} {time_str:<8}"
              f"{str(round(temp)) + unit_symbol:<8}"
              f"{description.title():<20}"
              f"{str(round(wind_speed)) + '' + wind_unit:<8}")



    except (KeyError, IndexError) as e:
        logging.warning(f"Missing data in forecast entry: {e}")
        continue

logging.info("Forecast displayed successfully.")
