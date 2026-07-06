"""
Real-time weather using OpenWeatherMap's free tier.
Get a free key at https://openweathermap.org/api and set it as an
environment variable: OPENWEATHER_API_KEY=your-key-here (add it to .env)
"""

import os
import requests


def get_weather(location, date=None):
    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        return "Weather lookup is not configured (missing OPENWEATHER_API_KEY)."

    try:
        response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": location, "appid": api_key, "units": "metric"},
            timeout=5,
        )
        data = response.json()

        if response.status_code != 200:
            return f"Could not find weather for '{location}'."

        description = data["weather"][0]["description"].title()
        temp = round(data["main"]["temp"])
        return f"{description}, {temp}°C"

    except requests.RequestException:
        return "Weather service is unavailable right now."