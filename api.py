import requests

#docs: https://open-meteo.com/en/docs
#docs: https://docs.python-requests.org/en/latest/user/quickstart/#

geocodingUrl = "https://geocoding-api.open-meteo.com/v1/search"
forecastUrl  = "https://api.open-meteo.com/v1/forecast"

# WMO Weather interpretation codes 

WMO_codes = {
    0:  ("Clear sky", "☀️"),
    1:  ("Mainly clear", "🌤️"),
    2:  ("Partly cloudy", "⛅"),
    3:  ("Overcast", "☁️"),
    45: ("Foggy", "🌫️"),
    48: ("Icy fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    56: ("Light freezing drizzle", "🌧️"),
    57: ("Dense freezing drizzle", "🌧️"),
    61: ("Slight rain", "🌧️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    66: ("Light freezing rain", "🌨️"),
    67: ("Heavy freezing rain", "🌨️"),
    71: ("Slight snow", "🌨️"),
    73: ("Moderate snow", "❄️"),
    75: ("Heavy snow", "❄️"),
    77: ("Snow grains", "❄️"),
    80: ("Slight showers", "🌦️"),
    81: ("Moderate showers", "🌧️"),
    82: ("Violent showers", "⛈️"),
    85: ("Slight snow showers", "🌨️"),
    86: ("Heavy snow showers", "❄️"),
    95: ("Storm", "⛈️"),
    96: ("Hailstorm", "⛈️"),
    99: ("Hailstorm", "⛈️"),
}

#Open-Meteo API doesn't accept city names, only accepts coordinates -> use geocoding api:
def geocode_city(city_name: str) -> dict | None:
    # Convert city name in string type to coordinates, return dict type with keys: name, country, latitude, longitude, timezone, none if city isnt found
    try:
        response = requests.get(geocodingUrl, params={
            "name": city_name,
            "count": 1, #get top match only
            "language": "en",
            "format": "json"
        }, timeout=10)
        response.raise_for_status()
        data = response.json()

        if not data.get("results"):
            return None
        
        result = data["results"][0]
        return{
            "name" : result["name"],
            "country" : result.get("country_code",""), #return empty if doesnt exist
            "latitude" : result["latitude"],
            "longitude": result["longitude"],
            "timezone" : result.get("timezone", "UTC")
        }
    except requests.RequestException as e:
        raise ConnectionError(f"Geocoding request failed: {e}")

def get_weather (latitude: float, longitude: float, timezone: str) -> dict:
    # Fetch weather for upcoming 7 days, return dict containing current temperature (current) and upcoming temperature for 7 days (daily)
    try:
        response = requests.get(forecastUrl, params={
            "latitude": latitude,
            "longitude": longitude,
            "timezone": timezone,
            "current": "temperature_2m,windspeed_10m,weathercode",
            "daily": "weathercode,temperature_2m_max,temperature_2m_min,precipitation_sum",
            "forecast_days": 7,
            "wind_speed_unit": "kmh"
        }, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data
    
    except requests.RequestException as e:
        raise ConnectionError(f"Weather request failed: {e}")
    

def parse_forecast(raw: dict) -> dict:
    # Organize raw API json response into clean fields, by each day
    current = raw["current"]
    daily = raw["daily"]

    wmo_code = current["weathercode"]
    current_description, current_icon = WMO_codes.get(wmo_code, ("N/A", "?")) #placeholder variables
    
    #Build a list of daily forecast dicts for easier access
    forecast_days = []
    for i in range(len(daily["time"])):
        day_code = daily["weathercode"][i]
        day_desc, day_icon = WMO_codes.get(day_code,("N/A", "?"))
        forecast_days.append({
            "date": daily["time"][i],
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "precipitation": daily["precipitation_sum"][i],
            "description" : day_desc, 
            "icon" : day_icon
        })
    return {
        "temperature": current["temperature_2m"],
        "windspeed": current["windspeed_10m"],
        "description": current_description,
        "icon": current_icon,
        "forecast": forecast_days

    }

def fetch_all(city_name: str) -> dict:
    location = geocode_city(city_name)
    if location is None:
        raise ValueError(f"'{city_name}' not found. Try again.")
    raw_weather = get_weather(location["latitude"], location["longitude"], location["timezone"])
    result = parse_forecast(raw_weather)

    return{
        "city": location["name"],
        "country": location["country"],
        **result
    }

 