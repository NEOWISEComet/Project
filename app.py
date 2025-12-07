from flask import Flask, redirect, render_template, request, url_for
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

from yahoofinance import yf_fetch_data, yf_format_latest_close, yf_create_candlestick

# Should be seperate file since both yf and tiingo can use same functions after normalization
from yahoofinance import yf_create_ema_sma, yf_create_macd, yf_create_rsi, yf_compare_chart

# Default Date Range
today = datetime.today().strftime('%Y-%m-%d')
one_year_ago = (datetime.today() - timedelta(days=365)).strftime('%Y-%m-%d')

# Landing Page, Ticker_Symbol, Redirect to Home, Default;One Year Range
@app.route('/', methods=['GET', 'POST'])
def landing():
    if request.method == 'POST':
        symbol = request.form.get('search_ticker')
        start = request.form.get('start_date') or one_year_ago
        end = request.form.get('end_date') or today

        return redirect(url_for('home', ticker=symbol, start=start, end=end))
    
    return render_template('landing.html')

@app.route('/home', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        symbol = request.form.get('search_ticker')
        start = request.form.get('start_date') or one_year_ago
        end = request.form.get('end_date') or today
        return redirect(url_for('home', ticker=symbol, start=start, end=end))
    
    # GET request, Redirect '/'
    ticker = request.args.get("ticker")
    start = request.args.get("start") or one_year_ago
    end = request.args.get("end") or today

    if not ticker:
        return render_template("home.html", message="Please enter a ticker", chart_candle=None, chart_ema_sma=None, 
                               chart_macd=None, chart_rsi=None, ticker_display="", start="", end="")
    
    df, error = yf_fetch_data(ticker, start, end)
    if error:
        return render_template("home.html",
                            chart_candle=None, chart_ema_sma=None,
                            chart_macd=None, chart_rsi=None,
                            message=error, ticker_display=ticker,
                            start=start, end=end)

    chart_candle, err1 = yf_create_candlestick(df, ticker)
    chart_ema_sma, err2 = yf_create_ema_sma(df, ticker)
    chart_macd, err3 = yf_create_macd(df, ticker)
    chart_rsi, err4 = yf_create_rsi(df, ticker)

    # Combine chart errors if any, should be seperated errors
    errors = [e for e in [err1, err2, err3, err4] if e]
    message = "; ".join(errors) if errors else None

    ticker_display = yf_format_latest_close(df, ticker)

    return render_template("home.html",
                        chart_candle=chart_candle,
                        chart_ema_sma=chart_ema_sma,
                        chart_macd=chart_macd,
                        chart_rsi=chart_rsi,
                        message=message,
                        ticker_display=ticker_display,
                        start=start, end=end)

@app.route('/compare', methods=['GET', 'POST'])
def compare():
    price_chart = ""
    volume_chart = ""
    ticker_color_data = []
    selected_tickers = request.form.getlist("tickers") if request.method == "POST" else []

    start = request.form.get("start_date") or one_year_ago
    end = request.form.get("end_date") or today

    if request.method == "POST" and selected_tickers:
        price_chart, volume_chart, ticker_color_data = yf_compare_chart(selected_tickers, start, end)

    return render_template(
        "compare.html",
        price_chart=price_chart,
        volume_chart=volume_chart,
        selected_tickers=selected_tickers,
        ticker_color_data=ticker_color_data,
        start=start,
        end=end
    )


if __name__ == '__main__':
    app.run(debug=True)