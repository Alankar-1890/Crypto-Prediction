# chart.py

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from mplfinance.original_flavor import candlestick_ohlc

def draw_chart(candles, timeframe='30D'):
    """
    Draw a candlestick chart using matplotlib and mplfinance.
    candles: list of dicts with keys: time (datetime), open, high, low, close
    timeframe: str, label to indicate chart range (e.g., '5m', '1D', etc.)
    """
    ohlc = []
    for c in candles:
        # Convert datetime to matplotlib float date format
        date_num = mdates.date2num(c["time"])
        ohlc.append([date_num, c["open"], c["high"], c["low"], c["close"]])

    fig, ax = plt.subplots(figsize=(12, 6))
    candlestick_ohlc(ax, ohlc, width=0.6, colorup='green', colordown='red')

    # Format x-axis with date labels
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    plt.xticks(rotation=45)

    plt.title(f"Bitcoin (BTC) Price Chart - {timeframe}")
    plt.xlabel("Date")
    plt.ylabel("Price (USD)")
    plt.tight_layout()
    plt.grid(True)
    plt.show()


# Example usage:
if __name__ == "__main__":
    import datetime

    # Example dummy data
    sample_candles = [
        {"time": datetime.datetime(2023, 5, 1, 10), "open": 100, "high": 110, "low": 90, "close": 105},
        {"time": datetime.datetime(2023, 5, 1, 11), "open": 105, "high": 115, "low": 95, "close": 108},
        {"time": datetime.datetime(2023, 5, 1, 12), "open": 108, "high": 118, "low": 98, "close": 112},
        {"time": datetime.datetime(2023, 5, 1, 13), "open": 112, "high": 122, "low": 102, "close": 118},
    ]

    draw_chart(sample_candles, timeframe='4H')
