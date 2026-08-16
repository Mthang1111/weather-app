# Weather Forecast App 🌤️ 

A weather forecast web app built with Python and Streamlit.

![Weather view](screenshots/WeatherAppScreenshot.png)


## Features
- Search any city in the world for live weather conditions
- 7-day forecast with highest and lowest temperature of the day
- Temperature trend chart
- Search history saved to a local SQLite database

## Tech Stack
- **Python**: core language
- **Streamlit**: web UI framework
- **Open-Meteo API**: free weather and geocoding API that doesn't require API key
- **SQLite**: lightweight local database to store search history
- **Plotly**: interactive charts
- **Pandas**: data manipulation

## Project Structure
- **app.py**: Streamlit/Web UI
- **api.py**: Open-Meteo API requests and data parsing
- **db.py**: SQLite database

## Live Demo (History is stored as the timezone you chose upon calling the API) 
https://weather-app-n3jtvyjmwprjiyzfehw29f.streamlit.app/

## Local Deploy
```bash
pip install -r requirements.txt
streamlit run app.py
```
