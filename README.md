# AscentLabs_Python_Task6: Live Weather Check

Type any city and get its current weather, pulled live from the internet using the free [Open-Meteo](https://open-meteo.com/) API. No sign-up and no API key needed.

## How it works

1. The city name is turned into coordinates with Open-Meteo's geocoding API.
2. Those coordinates are used to fetch the current weather from Open-Meteo's forecast API.
3. The weather code is turned into words (for example `2` becomes "Partly cloudy") and shown clearly.

## Features

- Temperature and current conditions in words
- Unknown cities and network problems (no internet, timeouts, server errors, odd replies) show a friendly message instead of crashing
- **Level-ups:**
  - "Feels like" temperature, humidity and wind speed
  - Compare the weather in several cities in one table
- **My own extra:** the comparison also tells you which city is the warmest and which is the coolest

## How to run

You need Python 3.8 or newer and an internet connection. No extra packages are required, because it uses Python's built-in `urllib`.

```bash
git clone https://github.com/Saksham-2323/AscentLabs_Python_Task6.git
cd AscentLabs_Python_Task6
python weather.py
```

On some systems the command is `python3 weather.py`.

## Sample output

The numbers below are just an example. Live weather changes every time you run it.

```
=== Live Weather Check ===
1. Weather in one city
2. Compare several cities
3. Quit

Choose an option (1-3): 1
City name: Mumbai

Weather in Mumbai, Maharashtra, India
  Conditions:   Clear sky
  Temperature:  28.3 °C (feels like 30.3 °C)
  Humidity:     60 %
  Wind speed:   12.1 km/h

=== Live Weather Check ===
1. Weather in one city
2. Compare several cities
3. Quit

Choose an option (1-3): 2
Cities separated by commas (for example: Pune, Delhi, London): Mumbai,Delhi

City        Temp     Feels  Humidity        Wind  Conditions
Mumbai    28.3°C    30.3°C       60%   12.1 km/h  Clear sky
Delhi     14.2°C    12.4°C       64%    7.9 km/h  Overcast

Warmest: Mumbai. Coolest: Delhi.

=== Live Weather Check ===
1. Weather in one city
2. Compare several cities
3. Quit

Choose an option (1-3): 3
Goodbye! Stay dry.
```


## How the code is organised

- `fetch_json` is the only function that touches the internet. It uses a timeout and turns every kind of failure into a friendly `WeatherError`.
- `parse_location` and `parse_weather` each read one JSON reply, in their own functions.
- `get_city_weather` joins the two steps together.
- The menu functions are the only ones that print or ask for input.

## What I learned

Making web requests, reading JSON data, and handling a failed lookup gracefully.
