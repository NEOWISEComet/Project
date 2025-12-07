import pandas as pd
import numpy as np
import plotly.io as pio
import plotly.graph_objects as go
import os
import requests
from plotly.subplots import make_subplots

TIINGO_API_KEY = os.getenv("TIINGO_API_KEY")

# Haven't tested, fucntions from yf can be reused since we normalize columns (hopefully but need testing)
# Fetch Data from Tiingo API
def tiingo_fetch_data(ticker, start, end):
    try:
        url = f"https://api.tiingo.com/tiingo/daily/{ticker}/prices"
        params = {
            "startDate": start,
            "endDate": end,
            "token": TIINGO_API_KEY
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        if not data:
            return None, "No data available"

        # Convert JSON to DataFrame
        df = pd.DataFrame(data)
        df["date"] = pd.to_datetime(df["date"])
        df.set_index("date", inplace=True)

        # Normalize column names to match yfinance style, to reuse plotting functions
        df.rename(columns={
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume"
        }, inplace=True)

        return df, None
    except Exception as e:
        return None, f"Data fetch error: {e}"