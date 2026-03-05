import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA

MONTH_MAP = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12
}

# --------------------------
# PREPROCESSING
# --------------------------
def preprocess_data(df):
    required_cols = ["City", "Crime_Count", "Month", "Year"]

    # Check columns exist
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(
                f"Dataset missing required column: {col}. Found columns: {list(df.columns)}"
            )

    # Convert Month to number
    df["Month_Num"] = df["Month"].map(MONTH_MAP)

    # Convert to numeric
    df["Crime_Count"] = pd.to_numeric(df["Crime_Count"], errors="coerce")
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce")

    # Construct Date
    df["Date"] = pd.to_datetime(
        df["Year"].astype(int).astype(str) + "-" +
        df["Month_Num"].astype(int).astype(str) + "-01",
        errors="coerce"
    )

    # Remove invalid rows
    df = df.dropna(subset=["Date", "Crime_Count"])
    return df


# --------------------------
# PREDICTION FUNCTION
# --------------------------
def predict_next_months(df, city, months_ahead=3):
    df = preprocess_data(df)

    # Filter for selected city
    city_df = df[df["City"].str.lower() == city.lower()].copy()

    if city_df.empty:
        return pd.DataFrame({"Month": [], "Predicted_Crime_Count": []})

    # Sort
    city_df = city_df.sort_values("Date")
    ts = city_df.set_index("Date")["Crime_Count"]

    # Not enough data → moving average fallback
    if len(ts) < 8:
        avg_val = int(ts.mean())
        last_date = ts.index[-1]

        future_months = [
            (last_date + pd.DateOffset(months=i+1)).strftime("%B")
            for i in range(months_ahead)
        ]
        return pd.DataFrame({
            "Month": future_months,
            "Predicted_Crime_Count": [avg_val] * months_ahead
        })

    # ARIMA Model
    try:
        model = ARIMA(ts, order=(2, 1, 1))
        model_fit = model.fit()
        forecast = model_fit.forecast(steps=months_ahead)
    except:
        # Fallback if ARIMA fails
        avg_val = int(ts.mean())
        last_date = ts.index[-1]
        future_months = [
            (last_date + pd.DateOffset(months=i+1)).strftime("%B")
            for i in range(months_ahead)
        ]
        return pd.DataFrame({
            "Month": future_months,
            "Predicted_Crime_Count": [avg_val] * months_ahead
        })

    # Future months
    last_date = ts.index[-1]
    future_dates = [last_date + pd.DateOffset(months=i+1) for i in range(months_ahead)]
    future_months = [d.strftime("%B") for d in future_dates]

    # Return result
    return pd.DataFrame({
        "Month": future_months,
        "Predicted_Crime_Count": np.round(forecast).astype(int)
    })
