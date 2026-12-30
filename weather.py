"""Live Weather Check: type a city and get its current weather from Open-Meteo (no API key needed)."""

import json
import socket
import urllib.error
import urllib.parse
import urllib.request

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 10
CURRENT_FIELDS = "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m"

# WMO weather codes used by Open-Meteo, turned into words.
WEATHER_DESCRIPTIONS = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Freezing fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    56: "Light freezing drizzle", 57: "Dense freezing drizzle",
    61: "Light rain", 63: "Moderate rain", 65: "Heavy rain",
    66: "Light freezing rain", 67: "Heavy freezing rain",
    71: "Light snow", 73: "Moderate snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    85: "Light snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with light hail", 99: "Thunderstorm with heavy hail",
}

MENU = """
=== Live Weather Check ===
1. Weather in one city
2. Compare several cities
3. Quit
"""


class WeatherError(Exception):
    """Raised for anything that stops us getting the weather (with a friendly message)."""


# ---------- Talking to the internet ----------

def fetch_json(url, params):
    """Download a URL with the given query parameters and return the parsed JSON."""
    full_url = f"{url}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(full_url, timeout=TIMEOUT_SECONDS) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise WeatherError(f"The weather service sent back an error (status {error.code}).") from error
    except urllib.error.URLError as error:
        raise WeatherError("Couldn't reach the weather service. Check your internet connection.") from error
    except (socket.timeout, TimeoutError) as error:
        raise WeatherError("The weather service took too long to answer. Please try again.") from error
    except json.JSONDecodeError as error:
        raise WeatherError("The weather service sent back something unexpected.") from error


# ---------- Reading the JSON (each reply is parsed in its own function) ----------

def parse_location(data, city_name):
    """Pull the best match's name, full place label and coordinates out of a geocoding reply."""
    results = data.get("results")
    if not results:
        raise WeatherError(f'Couldn\'t find a city called "{city_name}". Check the spelling and try again.')
    place = results[0]
    try:
        label_parts = [place["name"], place.get("admin1"), place.get("country")]
        return {
            "name": place["name"],
            "label": ", ".join(part for part in label_parts if part),
            "latitude": place["latitude"],
            "longitude": place["longitude"],
        }
    except KeyError as error:
        raise WeatherError("The weather service sent back something unexpected.") from error


def describe_weather(code):
    """Turn a weather code into words."""
    return WEATHER_DESCRIPTIONS.get(code, "Unknown conditions")


def parse_weather(data):
    """Pull the current conditions out of a forecast reply."""
    try:
        current = data["current"]
        units = data["current_units"]
        return {
            "conditions": describe_weather(current["weather_code"]),
            "temperature": current["temperature_2m"],
            "feels_like": current["apparent_temperature"],
            "humidity": current["relative_humidity_2m"],
            "wind_speed": current["wind_speed_10m"],
            "temperature_unit": units["temperature_2m"],
            "humidity_unit": units["relative_humidity_2m"],
            "wind_unit": units["wind_speed_10m"],
        }
    except KeyError as error:
        raise WeatherError("The weather service sent back something unexpected.") from error


# ---------- Putting it together ----------

def get_city_weather(city_name):
    """Return (location, weather) for a city, or raise WeatherError."""
    geocoding = fetch_json(
        GEOCODING_URL, {"name": city_name, "count": 1, "language": "en", "format": "json"}
    )
    location = parse_location(geocoding, city_name)
    forecast = fetch_json(
        FORECAST_URL,
        {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": CURRENT_FIELDS,
        },
    )
    return location, parse_weather(forecast)


def find_extremes(results):
    """Return the (hottest, coolest) city names from a list of (location, weather) pairs."""
    hottest = max(results, key=lambda pair: pair[1]["temperature"])
    coolest = min(results, key=lambda pair: pair[1]["temperature"])
    return hottest[0]["name"], coolest[0]["name"]


# ---------- Menu actions (the only place that talks to the user) ----------

def show_weather(location, weather):
    unit = weather["temperature_unit"]
    print(f"\nWeather in {location['label']}")
    print(f"  Conditions:   {weather['conditions']}")
    print(f"  Temperature:  {weather['temperature']} {unit} (feels like {weather['feels_like']} {unit})")
    print(f"  Humidity:     {weather['humidity']} {weather['humidity_unit']}")
    print(f"  Wind speed:   {weather['wind_speed']} {weather['wind_unit']}")


def show_comparison(results):
    width = max(len(location["name"]) for location, _ in results)
    print(f"\n{'City'.ljust(width)}  {'Temp':>8}  {'Feels':>8}  {'Humidity':>8}  {'Wind':>10}  Conditions")
    for location, weather in results:
        unit = weather["temperature_unit"]
        print(
            f"{location['name'].ljust(width)}  "
            f"{str(weather['temperature']) + unit:>8}  "
            f"{str(weather['feels_like']) + unit:>8}  "
            f"{str(weather['humidity']) + weather['humidity_unit']:>8}  "
            f"{str(weather['wind_speed']) + ' ' + weather['wind_unit']:>10}  "
            f"{weather['conditions']}"
        )
    if len(results) > 1:
        hottest, coolest = find_extremes(results)
        print(f"\nWarmest: {hottest}. Coolest: {coolest}.")


def handle_one_city():
    city = input("City name: ").strip()
    if not city:
        print("Please type a city name.")
        return
    try:
        location, weather = get_city_weather(city)
    except WeatherError as error:
        print(error)
    else:
        show_weather(location, weather)


def handle_compare():
    text = input("Cities separated by commas (for example: Pune, Delhi, London): ")
    cities = [city.strip() for city in text.split(",") if city.strip()]
    if len(cities) < 2:
        print("Please enter at least two cities, separated by commas.")
        return

    results = []
    for city in cities:
        try:
            results.append(get_city_weather(city))
        except WeatherError as error:
            print(f"{city}: {error}")
    if results:
        show_comparison(results)


def main():
    actions = {"1": handle_one_city, "2": handle_compare}
    while True:
        print(MENU)
        choice = input("Choose an option (1-3): ").strip()
        if choice == "3":
            print("Goodbye! Stay dry.")
            break
        action = actions.get(choice)
        if action is None:
            print("Please enter 1, 2 or 3.")
        else:
            action()


if __name__ == "__main__":
    main()
