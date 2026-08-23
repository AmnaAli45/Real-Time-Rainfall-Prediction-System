# import streamlit as st
# import pandas as pd
# import requests
# import pickle
# import numpy as np


# with open("rainfall_prediction_model.pkl", "rb") as f:
#     artifact = pickle.load(f)

# model = artifact["model"]


# columns = [col.strip() for col in artifact["feature_names"]]

# scaler = artifact.get("scaler", None)

# if scaler and hasattr(scaler, "feature_names_in_"):
    
#     scaler.feature_names_in_ = np.array([col.strip() for col in scaler.feature_names_in_])

# API_KEY = "c71d02c1e3e856176d1185b1076dc5b2"

# def get_weather_by_city(city):
#     url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
#     return requests.get(url).json()

# def get_weather_by_coords(lat, lon):
#     url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
#     return requests.get(url).json()

# def prepare_input(data):
#     input_dict = {
#         "pressure": data["main"]["pressure"],
#         "humidity": data["main"]["humidity"],
#         "cloud": data["clouds"]["all"],
#         "winddirection": data["wind"].get("deg", 0),
#         "windspeed": data["wind"]["speed"]
#     }

#     df = pd.DataFrame([input_dict])

  
#     df = df.reindex(columns=columns, fill_value=0)

    
#     if scaler:
#         df_scaled = scaler.transform(df)
#         df = pd.DataFrame(df_scaled, columns=columns)

#     return df

# # Streamlit UI
# st.set_page_config(page_title="Rainfall Prediction")
# st.title("Rainfall Prediction App")

# option = st.radio(
#     "Select input method:",
#     ("City Name", "Current Location (Latitude / Longitude)")
# )

# if option == "City Name":
#     city = st.text_input("Enter city name")

#     if st.button("Predict Rain"):
#         if city:
#             data = get_weather_by_city(city)

#             if data.get("cod") != 200:
#                 st.error("City not found")
#             else:
#                 X = prepare_input(data)
#                 prediction = model.predict(X)[0]

#                 if prediction == 1:
#                     st.success("Rain is likely!")
#                 else:
#                     st.info("No rain expected.")
#         else:
#             st.warning("Please enter a city name")

# if option == "Current Location (Latitude / Longitude)":
#     col1, col2 = st.columns(2)
#     with col1:
#         lat = st.number_input("Latitude", value=24.8607)
#     with col2:
#         lon = st.number_input("Longitude", value=67.0011)

#     if st.button("Predict Rain"):
#         data = get_weather_by_coords(lat, lon)

#         if data.get("cod") != 200:
#             st.error("Invalid coordinates")
#         else:
#             X = prepare_input(data)
#             prediction = model.predict(X)[0]

#             if prediction == 1:
#                 st.success("Rain is likely!")
#             else:
#                 st.info("No rain expected.")


import streamlit as st
import pandas as pd
import requests
import pickle
import numpy as np

# ----------------------------
# Page Config
# ----------------------------
st.set_page_config(
    page_title="BarsaatAI",
    page_icon="🌧️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ----------------------------
# Custom CSS Styling
# ----------------------------
st.markdown("""
<style>
    /* Overall background */
    .stApp {
        background: linear-gradient(135deg, #e8f0fe 0%, #f5f9ff 45%, #eef4ff 100%);
    }

    /* Hide default streamlit branding clutter */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Hide the empty top header bar */
    header[data-testid="stHeader"] {
        display: none;
    }
    div[data-testid="stToolbar"] {
        display: none;
    }
    div[data-testid="stDecoration"] {
        display: none;
    }

    /* Remove extra top padding once header is gone */
    div.block-container {
        padding-top: 2rem;
    }

    /* Main container card */
    .main-card {
        background: #ffffff;
        padding: 2.2rem 2.4rem;
        border-radius: 18px;
        box-shadow: 0 10px 30px rgba(30, 64, 175, 0.08);
        border: 1px solid rgba(30, 64, 175, 0.06);
        margin-bottom: 1.2rem;
    }

    /* Title styling */
    .app-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1e3a8a;
        margin-bottom: 0.1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .app-subtitle {
        color: #64748b;
        font-size: 0.95rem;
        margin-bottom: 1.6rem;
    }

    /* Section labels */
    .section-label {
        font-weight: 600;
        color: #334155;
        font-size: 0.95rem;
        margin-top: 0.5rem;
        margin-bottom: 0.4rem;
    }

    /* Text input & number input */
    div[data-baseweb="input"] > div {
        border-radius: 10px !important;
        border: 1.5px solid #dbeafe !important;
        background-color: #f8fafc !important;
    }
    div[data-baseweb="input"] input {
        color: #1e293b !important;
        font-weight: 500;
    }

    /* Radio buttons */
    div[role="radiogroup"] label {
        font-weight: 500;
        color: #334155;
    }

    /* Predict button */
    div.stButton > button {
        background: linear-gradient(135deg, #2563eb, #1e40af);
        color: white;
        font-weight: 700;
        border-radius: 10px;
        border: none;
        padding: 0.6rem 1.8rem;
        font-size: 1rem;
        transition: all 0.2s ease-in-out;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(37, 99, 235, 0.35);
        background: linear-gradient(135deg, #1d4ed8, #1e3a8a);
    }

    /* Result cards */
    .result-rain {
        background: linear-gradient(135deg, #dbeafe, #bfdbfe);
        border-left: 6px solid #2563eb;
        padding: 1.2rem 1.4rem;
        border-radius: 12px;
        font-size: 1.15rem;
        font-weight: 700;
        color: #1e3a8a;
        margin-top: 1rem;
    }
    .result-norain {
        background: linear-gradient(135deg, #fef9c3, #fef3c7);
        border-left: 6px solid #d97706;
        padding: 1.2rem 1.4rem;
        border-radius: 12px;
        font-size: 1.15rem;
        font-weight: 700;
        color: #92400e;
        margin-top: 1rem;
    }

    /* Weather metrics row */
    .metric-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.9rem;
        text-align: center;
    }
    .metric-value {
        font-size: 1.3rem;
        font-weight: 700;
        color: #1e3a8a;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------
# Load Model
# ----------------------------
@st.cache_resource
def load_model():
    with open("rainfall_prediction_model.pkl", "rb") as f:
        artifact = pickle.load(f)
    model = artifact["model"]
    columns = [col.strip() for col in artifact["feature_names"]]
    scaler = artifact.get("scaler", None)
    if scaler and hasattr(scaler, "feature_names_in_"):
        scaler.feature_names_in_ = np.array([col.strip() for col in scaler.feature_names_in_])
    return model, columns, scaler

model, columns, scaler = load_model()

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
    return df, input_dict

def show_weather_metrics(data):
    d = {
        "Temp (°C)": data["main"]["temp"],
        "Humidity (%)": data["main"]["humidity"],
        "Pressure (hPa)": data["main"]["pressure"],
        "Wind (m/s)": data["wind"]["speed"],
    }
    cols = st.columns(4)
    for c, (label, value) in zip(cols, d.items()):
        with c:
            st.markdown(f"""
            <div class="metric-box">
                <div class="metric-value">{value}</div>
                <div class="metric-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

def show_result(prediction):
    if prediction == 1:
        st.markdown('<div class="result-rain">🌧️ Rain is likely! Carry an umbrella.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="result-norain">☀️ No rain expected today.</div>', unsafe_allow_html=True)

# ----------------------------
# UI Layout
# ----------------------------
st.markdown('<div class="app-title">🌦️ BarsaatAI</div>', unsafe_allow_html=True)
st.markdown('<div class="app-subtitle">Smart rain forecasts, powered by live weather data & machine learning.</div>', unsafe_allow_html=True)

st.markdown('<div class="section-label">Select input method</div>', unsafe_allow_html=True)
option = st.radio(
    "Select input method:",
    ("City Name", "Current Location (Latitude / Longitude)"),
    label_visibility="collapsed",
    horizontal=True
)

st.markdown("<br>", unsafe_allow_html=True)

if option == "City Name":
    st.markdown('<div class="section-label">Enter city name</div>', unsafe_allow_html=True)
    city = st.text_input("Enter city name", placeholder="e.g. Faisalabad", label_visibility="collapsed")

    predict_clicked = st.button("🔍 Predict Rain", use_container_width=False)

    if predict_clicked:
        if city:
            with st.spinner("Fetching live weather data..."):
                data = get_weather_by_city(city)
            if data.get("cod") != 200:
                st.error("⚠️ City not found. Please check the spelling and try again.")
            else:
                X, raw = prepare_input(data)
                prediction = model.predict(X)[0]
                st.markdown("<br>", unsafe_allow_html=True)
                show_weather_metrics(data)
                show_result(prediction)
        else:
            st.warning("⚠️ Please enter a city name")

if option == "Current Location (Latitude / Longitude)":
    st.markdown('<div class="section-label">Enter coordinates</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        lat = st.number_input("Latitude", value=24.8607)
    with col2:
        lon = st.number_input("Longitude", value=67.0011)

    predict_clicked = st.button("🔍 Predict Rain", use_container_width=False)

    if predict_clicked:
        with st.spinner("Fetching live weather data..."):
            data = get_weather_by_coords(lat, lon)
        if data.get("cod") != 200:
            st.error("⚠️ Invalid coordinates. Please try again.")
        else:
            X, raw = prepare_input(data)
            prediction = model.predict(X)[0]
            st.markdown("<br>", unsafe_allow_html=True)
            show_weather_metrics(data)
            show_result(prediction)

st.markdown(
    '<p style="text-align:center; color:#94a3b8; font-size:0.8rem;">BarsaatAI · Built with Streamlit · Weather data by OpenWeatherMap</p>',
    unsafe_allow_html=True
)