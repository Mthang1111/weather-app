import sqlite3
import pytz
from datetime import datetime

#docs: https://docs.python.org/3/library/sqlite3.html

def get_connections():
    con = sqlite3.connect("weather_history.db") #open a connection to sqlite3 database
    con.row_factory = sqlite3.Row #row factory for better objects fetching (call name instead of index)
    return con

def initialize_db():
    """
    Create table if it doesnt exist yet
    Fields:
      id: auto-incrementing primary key
      city: the search term the user typed
      country: resolved country code from the geocoding API
      searched_at: timestamp of the lookup (stored as text in ISO format)
      temperature_c: current celcius temperature at time of search
      weather_desc: e.g. "Partly cloudy"
    """
    con = get_connections()
    con.execute(""" 
          CREATE TABLE IF NOT EXISTS search (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                country TEXT NOT NULL,
                searched_at TEXT NOT NULL,
                temperature_c REAL,
                weather_desc TEXT
           )      
    """)
    con.commit()
    con.close()

def insert_search(city: str, country: str, temperature_c: float, weather_desc: str, timezone = "US/Eastern"):
    #Insert one row into search table; ? placeholders used to bind data to quaries avoiding sql injection
    local_time = datetime.now(pytz.timezone(timezone)).strftime("%Y-%m-%d %H:%M")
    con = get_connections()

    # Get latest search
    last = con.execute("""
        SELECT searched_at FROM search
        WHERE city = ?
        ORDER BY searched_at DESC LIMIT 1
    """,(city,)).fetchone()

    # Skip insert if search result too recent
    if last: #only run if last return result
        last_time = datetime.strptime(last["searched_at"],"%Y-%m-%d %H:%M")
        diff = datetime.now(pytz.timezone(timezone)).replace(tzinfo=None) - last_time
        if diff.total_seconds() < 180:
            con.close()
            return

    # Insert if search insert isn't recent
    con.execute("""
        INSERT INTO search (city, country, searched_at, temperature_c, weather_desc)
        VALUES (?, ?, ?, ?, ?)
    """, (city, country, local_time, temperature_c, weather_desc))
    con.commit()
    con.close()

def get_history(limit: int = 50):
    # Return recent limits search with newest first
    con = get_connections()
    rows = con.execute("""
        SELECT city, country, searched_at, temperature_c, weather_desc
        FROM search
        ORDER BY searched_at desc
        LIMIT ?
    """, (limit,)).fetchall()
    con.close()
    return rows

def clear_history():
    con = get_connections()
    con.execute("DELETE FROM search")
    con.commit()
    con.close()

 