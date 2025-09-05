import requests
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from mplfinance.original_flavor import candlestick_ohlc

TIMEFRAMES = {
    '5m': 1,
    '15m': 1,
    '30m': 1,
    '1h': 1,
    '4h': 7,
    '1d': 30
}

def get_ohlc_data(days, interval):
    url = f'https://api.coingecko.com/api/v3/coins/bitcoin/ohlc?vs_currency=usd&days={days}'
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        candles = []
        for item in data:
            candles.append({
                "time": datetime.fromtimestamp(item[0] / 1000),
                "open": item[1],
                "high": item[2],
                "low": item[3],
                "close": item[4]
            })
        return candles
    except Exception as e:
        print(f"Error fetching data: {e}")
        return []

def draw_chart(candles, title):
    ohlc = []
    for c in candles:
        date_num = mdates.date2num(c["time"])
        ohlc.append([date_num, c["open"], c["high"], c["low"], c["close"]])

    fig, ax = plt.subplots()
    candlestick_ohlc(ax, ohlc, width=0.01, colorup='green', colordown='red')

    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())

    plt.xticks(rotation=45)
    plt.title(title)
    plt.xlabel("Time")
    plt.ylabel("Price (USD)")
    plt.tight_layout()
    plt.show()

def get_current_price():
    try:
        url = 'https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd'
        res = requests.get(url)
        res.raise_for_status()
        return res.json()['bitcoin']['usd']
    except Exception as e:
        print(f"Error fetching current price: {e}")
        return None

def find_support_resistance(candles):
    supports, resistances = [], []
    for i in range(1, len(candles) - 1):
        if candles[i]['low'] < candles[i - 1]['low'] and candles[i]['low'] < candles[i + 1]['low']:
            supports.append(candles[i]['low'])
        if candles[i]['high'] > candles[i - 1]['high'] and candles[i]['high'] > candles[i + 1]['high']:
            resistances.append(candles[i]['high'])
    support = min(supports) if supports else candles[-1]['low']
    resistance = max(resistances) if resistances else candles[-1]['high']
    return support, resistance

def calculate_rsi(candles, period=14):
    gains = losses = 0
    for i in range(-period, -1):
        change = candles[i]['close'] - candles[i - 1]['close']
        if change > 0:
            gains += change
        else:
            losses -= change
    avg_gain = gains / period
    avg_loss = losses / period
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def get_signal(current_price, support, resistance, rsi):
    if current_price <= support * 1.03 and rsi < 50:
        return 'BUY'
    elif current_price >= resistance * 0.97 and rsi > 50:
        return 'SELL'
    else:
        return 'HOLD'

def calc_target_stoploss(signal, support, resistance):
    if signal == 'BUY':
        return resistance, support * 0.99
    elif signal == 'SELL':
        return support * 0.99, resistance * 1.01
    else:
        return None, None

def main():
    print("Select Timeframe:")
    for key in TIMEFRAMES:
        print(f"- {key}")
    tf = input("Enter timeframe (e.g., 5m, 15m, 1h): ").lower()

    if tf not in TIMEFRAMES:
        print("Invalid timeframe.")
        return

    days = TIMEFRAMES[tf]
    candles = get_ohlc_data(days, tf)

    if not candles:
        print("No data to display.")
        return

    draw_chart(candles, f"BTC/USD Chart - {tf.upper()}")

    current_price = get_current_price()
    if current_price is None:
        return

    support, resistance = find_support_resistance(candles)
    rsi = calculate_rsi(candles)
    signal = get_signal(current_price, support, resistance, rsi)
    target, stoploss = calc_target_stoploss(signal, support, resistance)

    print(f"\nCurrent Price: ${current_price:.2f}")
    print(f"Support Level: ${support:.2f}")
    print(f"Resistance Level: ${resistance:.2f}")
    print(f"RSI: {rsi:.2f}")
    print(f"Signal: {signal}")
    print(f"Target Price: {f'${target:.2f}' if target else '-'}")
    print(f"Stop Loss: {f'${stoploss:.2f}' if stoploss else '-'}")

if __name__ == "__main__":
    main()