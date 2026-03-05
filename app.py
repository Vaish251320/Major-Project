import streamlit as st
import pandas as pd
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium
from modules.predictor import predict_next_months
from modules.hotspot import find_hotspots

st.set_page_config(page_title="AI Crime Prediction", layout="wide")

st.markdown("<h2>AI Crime Prediction & Hotspot Mapping</h2>", unsafe_allow_html=True)

# ================= SIDEBAR ====================
with st.sidebar:
    st.header("Controls")
    uploaded = st.file_uploader("Upload CSV", type=["csv"])

    try:
        sample = pd.read_csv("data/crime_data.csv")
        all_cities = sorted(sample["City"].unique())
    except:
        all_cities = ["--None--"]

    show_heatmap = st.checkbox("Show Heatmap", True)
    show_clusters = st.checkbox("Show Hotspots", True)
    selected_city = st.selectbox("Select City", ["--None--"] + all_cities)
    future_months = st.slider("Predict Months Ahead", 1, 12, 6)

# =============== LOAD DATA ===============
if uploaded:
    df = pd.read_csv(uploaded)
else:
    df = pd.read_csv("data/crime_data.csv")

required = ["State","City","Year","Month","Crime_Type","Crime_Count","Latitude","Longitude"]
if not all(c in df.columns for c in required):
    st.error("CSV missing required columns.")
    st.stop()

df["Crime_Count"] = pd.to_numeric(df["Crime_Count"], errors="coerce").fillna(0)

left, right = st.columns([3,2])

# =============== LEFT: MAP ===============
with left:
    st.subheader("India Crime Map")

    m = folium.Map(location=[22.5, 79.0], zoom_start=5, tiles="CartoDB positron")

    # Heatmap
    if show_heatmap:
        HeatMap(
            df[["Latitude","Longitude","Crime_Count"]].values.tolist(),
            radius=12,
            blur=10
        ).add_to(m)

    # Clusters
    if show_clusters:
        _, clusters = find_hotspots(df, eps_km=20, min_samples=4)
        for _, row in clusters.iterrows():
            folium.CircleMarker(
                [row["center_lat"], row["center_lon"]],
                radius=8,
                color="red",
                fill=True,
                fill_opacity=0.8,
                popup=f"Hotspot Crimes: {row['count']}"
            ).add_to(m)

    # City marker color logic
    def color_logic(c):
        if c > 480: return "red"
        elif c > 420: return "orange"
        elif c > 350: return "yellow"
        elif c > 300: return "green"
        else: return "blue"

    # Per-city markers
    for city, sub in df.groupby("City"):
        year = sub["Year"].max()
        latest = sub[sub["Year"] == year]

        year_total = latest["Crime_Count"].sum()

        # latest month crimes
        latest_month_count = latest.groupby("Month")["Crime_Count"].sum().iloc[-1]

        # prediction (fixed)
        preds = predict_next_months(df, city, months_ahead=12)
        next_year_pred = preds["Predicted_Crime_Count"].sum()

        popup = (
            f"<b>{city}</b><br>"
            f"Latest Month Crimes: {latest_month_count}<br>"
            f"Yearly Total Crimes: {year_total}<br>"
            f"Predicted Next Year: {int(next_year_pred)}"
        )

        folium.CircleMarker(
            [sub["Latitude"].mean(), sub["Longitude"].mean()],
            radius=7,
            color=color_logic(year_total),
            fill=True,
            fill_opacity=0.9,
            popup=popup
        ).add_to(m)

    st_folium(m, width=900, height=600)

# =============== RIGHT SIDE ===============
with right:
    st.subheader("Dataset Preview")
    st.dataframe(df.head(10))

    if selected_city != "--None--":
        st.subheader(f"{selected_city} Prediction")

        preds = predict_next_months(df, selected_city, months_ahead=future_months)
        st.write("Predicted Future Crimes:")
        st.table(preds)

        hist = df[df["City"] == selected_city].groupby(["Year","Month"])["Crime_Count"].sum().reset_index()
        st.write("Latest Historical Crimes:")
        st.dataframe(hist.tail(12))
