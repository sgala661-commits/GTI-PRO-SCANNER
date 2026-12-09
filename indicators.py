import math

def ema(values, period):
    if len(values) < period:
        return None
    k = 2 / (period + 1)
    result = sum(values[:period]) / period
    for value in values[period:]:
        result = value * k + result * (1 - k)
    return result

def rsi(values, period=14):
    if len(values) <= period:
        return None
    changes = [values[i] - values[i-1] for i in range(1, len(values))]
    gains = [max(x, 0) for x in changes]
    losses = [max(-x, 0) for x in changes]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for i in range(period, len(changes)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def atr(highs, lows, closes, period=14):
    if len(closes) < period + 1:
        return None
    tr = []
    for i in range(1, len(closes)):
        tr.append(max(highs[i]-lows[i], abs(highs[i]-closes[i-1]), abs(lows[i]-closes[i-1])))
    return sum(tr[-period:]) / period

def calculate(rows):
    # Angel One candle row: [timestamp, open, high, low, close, volume, optional OI]
    opens = [float(r[1]) for r in rows]
    highs = [float(r[2]) for r in rows]
    lows = [float(r[3]) for r in rows]
    closes = [float(r[4]) for r in rows]
    volumes = [float(r[5]) for r in rows]
    e9, e21, e50 = ema(closes, 9), ema(closes, 21), ema(closes, 50)
    fast = ema(closes, 12)
    slow = ema(closes, 26)
    macd_line = (fast - slow) if fast is not None and slow is not None else None
    rsi_value = rsi(closes)
    avg_vol = sum(volumes[-21:-1]) / max(1, len(volumes[-21:-1]))
    vol_ratio = volumes[-1] / avg_vol if avg_vol else 0
    typical = [(highs[i] + lows[i] + closes[i]) / 3 for i in range(len(rows))]
    vwap_window = min(30, len(rows))
    vwap_num = sum(typical[-vwap_window+i] * volumes[-vwap_window+i] for i in range(vwap_window))
    vwap_den = sum(volumes[-vwap_window:])
    vwap = vwap_num / vwap_den if vwap_den else closes[-1]
    return {
        "open": opens[-1], "high": highs[-1], "low": lows[-1], "close": closes[-1],
        "volume": volumes[-1], "ema9": e9, "ema21": e21, "ema50": e50,
        "macd": macd_line, "rsi": rsi_value, "volume_ratio": vol_ratio,
        "vwap": vwap, "atr": atr(highs, lows, closes),
        "support": min(lows[-20:]), "resistance": max(highs[-20:]),
        "closes": closes[-100:], "highs": highs[-100:], "lows": lows[-100:],
    }
