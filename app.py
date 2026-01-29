import streamlit as st
import pandas as pd
import requests
import pickle
import numpy as np


with open("rainfall_prediction_model.pkl", "rb") as f:
    artifact = pickle.load(f)

model = artifact["model"]


columns = [col.strip() for col in artifact["feature_names"]]

scaler = artifact.get("scaler", None)

if scaler and hasattr(scaler, "feature_names_in_"):
    
    scaler.feature_names_in_ = np.array([col.strip() for col in scaler.feature_names_in_])

API_KEY = "c71d02c1e3e856176d1185b1076dc5b2"

def get_weather_by_city(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    return requests.get(url).json()

def get_weather_by_coords(lat, lon):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
    return requests.get(url).json()

def prepare_input(data):
    input_dict = {
        "pressure": data["main"]["pressure"],
        "humidity": data["main"]["humidity"],
        "cloud": data["clouds"]["all"],
        "winddirection": data["wind"].get("deg", 0),
        "windspeed": data["wind"]["speed"]
    }

    df = pd.DataFrame([input_dict])

  
    df = df.reindex(columns=columns, fill_value=0)

    
    if scaler:
        df_scaled = scaler.transform(df)
        df = pd.DataFrame(df_scaled, columns=columns)

    return df

# Streamlit UI
st.set_page_config(page_title="Rainfall Prediction")
st.title("Rainfall Prediction App")

option = st.radio(
    "Select input method:",
    ("City Name", "Current Location (Latitude / Longitude)")
)

if option == "City Name":
    city = st.text_input("Enter city name")

    if st.button("Predict Rain"):
        if city:
            data = get_weather_by_city(city)

            if data.get("cod") != 200:
                st.error("City not found")
            else:
                X = prepare_input(data)
                prediction = model.predict(X)[0]

                if prediction == 1:
                    st.success("Rain is likely!")
                else:
                    st.info("No rain expected.")
        else:
            st.warning("Please enter a city name")

if option == "Current Location (Latitude / Longitude)":
    col1, col2 = st.columns(2)
    with col1:
        lat = st.number_input("Latitude", value=24.8607)
    with col2:
        lon = st.number_input("Longitude", value=67.0011)

    if st.button("Predict Rain"):
        data = get_weather_by_coords(lat, lon)

        if data.get("cod") != 200:
            st.error("Invalid coordinates")
        else:
            X = prepare_input(data)
            prediction = model.predict(X)[0]

            if prediction == 1:
                st.success("Rain is likely!")
            else:
                st.info("No rain expected.")
