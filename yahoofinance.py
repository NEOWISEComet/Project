import yfinance as yf
import pandas as pd
import numpy as np
import plotly.io as pio
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Fetch Data, Converting MultiIndex to Single Index, Converting Datetime
def yf_fetch_data(ticker, start, end):
    try:
        df = yf.download(ticker, start=start, end=end, auto_adjust=True)

        # Normalize to single-level columns
        if isinstance(df.columns, pd.MultiIndex):
            # Prefer the last column, but fall back to first level.
            last_lvl = df.columns.get_level_values(-1)
            if 'Close' in last_lvl:
                df.columns = last_lvl
            else:
                df.columns = df.columns.get_level_values(0)

        # Ensure the index is a DatetimeIndex
        try:
            df.index = pd.to_datetime(df.index)
        except Exception:
            pass
        if df.empty:
            return None, "No data available"
        
        return df, None
    except Exception as e:
        return None, f"Data fetch error: {e}"

# Format Ticker with Latest Close Price
def yf_format_latest_close(df, ticker):
    try:
        if 'Close' not in df.columns or df['Close'].empty:
            return ticker
        val = df['Close'].iloc[-1]
        if isinstance(val, (pd.Series, pd.DataFrame, np.ndarray)):
            val = val.values[-1]
        if pd.notna(val):
            return f"{ticker} - {float(val):.2f}"
        return ticker
    except Exception:
        return ticker

# Candlestick and Volume
def yf_create_candlestick(df, ticker):
    try:

        df = df.copy()
        try:
            df.index = pd.to_datetime(df.index)
        except Exception:
            pass
        df = df.sort_index()

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            row_heights=[0.7, 0.3], vertical_spacing=0.03)

        # Candlestick
        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='Candlestick',
            increasing_line_color='green',
            decreasing_line_color='red',
            increasing_fillcolor='rgba(0,128,0,0.6)',
            decreasing_fillcolor='rgba(255,0,0,0.6)'
        ), row=1, col=1)

        # Force axes correctly
        fig.update_xaxes(matches='x', row=1, col=1)
        fig.update_yaxes(matches='y', row=1, col=1)

        # Volume bars
        # Color volume bars by candle direction (green up | red down)
        up = df['Close'] >= df['Open']
        vol_colors = ['lightgreen' if v else 'lightcoral' for v in up]
        vol_m = (df['Volume'].astype(float) / 1e6).round(3)
        fig.add_trace(go.Bar(
            x=df.index,
            y=vol_m,
            name='Volume',
            marker_color=vol_colors,
            marker_line_width=0,
            orientation='v'
        ), row=2, col=1)

        # Latest close
        latest_close = df['Close'].iloc[-1]
        if isinstance(latest_close, (pd.Series, np.ndarray)):
            latest_close = latest_close.values[-1]
        latest_close_str = f"{float(latest_close):.2f}" if pd.notna(latest_close) else "N/A"

        # Layout
        fig.update_layout(
            title=f"{ticker} Candlestick & Volume (Latest: {latest_close_str})",
            template='plotly_white',
            height=700,
            showlegend=False,
            xaxis_rangeslider_visible=False,
            autosize=True,
            margin=dict(l=40, r=20, t=60, b=40)
        )

        try:
            min_p = float(df['Low'].min())
            max_p = float(df['High'].max())
            pad = (max_p - min_p) * 0.05
            fig.update_yaxes(title_text="Price", row=1, col=1, range=[min_p - pad, max_p + pad])
        except Exception:
            fig.update_yaxes(title_text="Price", row=1, col=1)
        # 'M' -> Millions
        fig.update_yaxes(title_text="Volume (M)", row=2, col=1, tickformat='.2f')


        return fig.to_html(full_html=False, include_plotlyjs='cdn'), None
    except Exception as e:
        return None, f"Candlestick error: {e}"

# calc EMA & SMA
def yf_create_ema_sma(df, ticker):
    try:
        df['SMA_20'] = df['Close'].rolling(20).mean()
        df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
        df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df.index, y=df['Close'], mode='lines', name='Close'))
        fig.add_trace(go.Scatter(x=df.index, y=df['SMA_20'], mode='lines', name='SMA 20'))
        fig.add_trace(go.Scatter(x=df.index, y=df['EMA_12'], mode='lines', name='EMA 12'))
        fig.add_trace(go.Scatter(x=df.index, y=df['EMA_26'], mode='lines', name='EMA 26'))
        fig.update_layout(title=f"{ticker} EMA & SMA Overlay", template='plotly_white', height=350,
                  autosize=True, margin=dict(l=40, r=20, t=50, b=40))

        return fig.to_html(full_html=False, include_plotlyjs="cdn"), None
    except Exception as e:
        return None, f"EMA/SMA error: {e}"

# calc MACD
def yf_create_macd(df, ticker):
    try:
        # Ensure EMA columns exist (compute if create_ema_sma wasn't called)
        if 'EMA_12' not in df.columns or 'EMA_26' not in df.columns:
            df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
            df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()

        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df.index, y=df['MACD'], mode='lines', name='MACD'))
        fig.add_trace(go.Scatter(x=df.index, y=df['Signal'], mode='lines', name='Signal'))
        fig.update_layout(title=f"{ticker} MACD", template='plotly_white', height=300,
                  autosize=True, margin=dict(l=40, r=20, t=40, b=40))
        return fig.to_html(full_html=False, include_plotlyjs="cdn"), None
    except Exception as e:
        return None, f"MACD error: {e}"

# calc RSI
def yf_create_rsi(df, ticker):
    try:
        delta = df['Close'].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.rolling(14).mean()
        avg_loss = loss.rolling(14).mean()
        rs = avg_gain / avg_loss
        df['RSI'] = 100 - (100 / (1 + rs))

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df.index, y=df['RSI'], mode='lines', name='RSI'))
        fig.update_layout(title=f"{ticker} RSI", template='plotly_white', height=300,
                  autosize=True, margin=dict(l=40, r=20, t=40, b=40))
        return fig.to_html(full_html=False, include_plotlyjs="cdn"), None
    except Exception as e:
        return None, f"RSI error: {e}"
    
# Comparison Charts

# Line Chart
def yf_compare_line_chart(fig, df, ticker, color):
    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["Close"],
            mode="lines",
            name=f"{ticker} Price",
            line=dict(width=2),
            marker_color=color,
        )
    )

# Volume Chart
def yf_compare_volume_chart(fig, df, ticker, color):
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=(df["Volume"] / 1e6).round(2),
            name=f"{ticker} Volume",
            marker_color=color,
            opacity=0.6,
            orientation='v'
        )
    )

# Create Compare Charts
# Is using yf
def yf_compare_chart(tickers, start, end):
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]
    volume_colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]

    fig_line = go.Figure()
    fig_volume = go.Figure()
    ticker_color_data = []

    for i, ticker in enumerate(tickers):
        df, err = yf_fetch_data(ticker, start, end)

        if err or df is None or df.empty:
            continue

        df = df.sort_index()
        df.index = pd.to_datetime(df.index)

        yf_compare_line_chart(fig_line, df, ticker, colors[i])
        yf_compare_volume_chart(fig_volume, df, ticker, volume_colors[i])
        ticker_color_data.append({"ticker": ticker, "color": colors[i]})

    # Update layout
    fig_line.update_layout(
        title="Stock Price Comparison", 
        template="plotly_white",
        height=400,
        autosize=True, 
        margin=dict(l=0, r=0, t=40, b=0),
        showlegend=False,
        )
    
    fig_volume.update_layout(
        title="Volume Comparison", 
        template="plotly_white", 
        height=400, 
        autosize=True, 
        showlegend=False,
        margin=dict(l=0, r=0, t=40, b=0)
        )

    return (
        fig_line.to_html(full_html=False, include_plotlyjs="cdn"),
        fig_volume.to_html(full_html=False, include_plotlyjs="cdn"),
        ticker_color_data
    )


# END