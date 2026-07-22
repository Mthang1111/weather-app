#docs: https://docs.streamlit.io/
#docs: https://plotly.com/python/line-charts/#line-plots-with-plotlyexpress


import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import pytz
from db import initialize_db, insert_search, get_history, clear_history

st.set_page_config(
    page_title= "Weather app",
    page_icon="🌤️",
    layout = "centered"
)

initialize_db()
timezone = st.selectbox("Select Your Timezone", options= pytz.common_timezones, index = pytz.common_timezones.index('US/Eastern'))

city_input = st.text_input("Enter City Name")
city_search = st.button("Search")

if "data" not in st.session_state:
    st.session_state["data"] = None

if city_search:
    from api import fetch_all
    try:
        data = fetch_all(city_input) 
        st.session_state["data"] = data
        insert_search(data["city"], data["country"], data["temperature"], data["description"], timezone)
    except ValueError as e:
        st.error(str(e))
    except ConnectionError as e:
        st.error(f"Network error: {e}")

if st.session_state["data"]:
    data = st.session_state["data"]

    tab1, tab2 = st.tabs(["Forecast", "History"])
    with tab1:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label = "City", value= data["city"] + ", " + data["country"])
        with col2:
            st.metric(label = "Temperature", value = str(data["temperature"]) + " ℃")
        with col3:
            st.metric(label = "Description", value = data["description"])
        st.write("7 days forecast:")

        cols = st.columns(7)
        for i, day in enumerate(data["forecast"]):
            with cols[i]:
                st.write(day["date"])
                st.write(day["description"])
                st.write(day["icon"])
                st.write(day["temp_max"])
                st.write(day["temp_min"])
        
        forecast_df = pd.DataFrame(data["forecast"])
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x = forecast_df["date"],
            y = forecast_df["temp_max"],
            mode = 'lines+markers',
            name = 'High Temperature'
        )
        )
        fig.add_trace(go.Scatter(
            x = forecast_df["date"],
            y = forecast_df["temp_min"],
            mode = 'lines+markers',
            name = 'Low Temperature'
        )
        )
        st.plotly_chart(fig, width = "stretch")

    with tab2:
        rows = get_history()
        df = pd.DataFrame([dict(row) for row in rows])
        df = df.rename(columns={
            "city" : "City",
            "country" : "Country",
            "searched_at" : "Searched at",
            "temperature_c": "Temp (°C)",
            "weather_desc": "Conditions"
        })
        st.dataframe(df, hide_index = True)
        history_clear = st.button("Clear History")
        if history_clear:
            clear_history()
            st.rerun()
 