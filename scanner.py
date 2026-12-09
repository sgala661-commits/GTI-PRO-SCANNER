from indicators import calculate

def _score(ind):
    score = 0
    if ind["ema9"] and ind["ema21"]:
        score += 1 if ind["ema9"] > ind["ema21"] else -1
    if ind["ema21"] and ind["ema50"]:
        score += 1 if ind["ema21"] > ind["ema50"] else -1
    if ind["close"] > ind["vwap"]:
        score += 1
    else:
        score -= 1
    if ind["macd"] is not None:
        score += 1 if ind["macd"] > 0 else -1
    if ind["rsi"] is not None:
        if 52 <= ind["rsi"] <= 72:
            score += 1
        elif 28 <= ind["rsi"] <= 48:
            score -= 1
    if ind["volume_ratio"] >= 1.5:
        score += 1 if ind["close"] > ind["open"] else -1
    return score

def scan_instrument(client, instrument):
    rows5 = client.candles(instrument["token"], "FIVE_MINUTE", days=4)
    rows15 = client.candles(instrument["token"], "FIFTEEN_MINUTE", days=8)
    ind5 = calculate(rows5)
    ind15 = calculate(rows15)
    score5 = _score(ind5)
    score15 = _score(ind15)
    combined = score5 + score15

    if combined >= 7 and ind5["close"] > ind5["vwap"]:
        side, label = "BUY", "STRONG BUY"
    elif combined <= -7 and ind5["close"] < ind5["vwap"]:
        side, label = "SELL", "STRONG SELL"
    else:
        return None

    price = ind5["close"]
    volatility = ind5["atr"] or price * 0.01
    if side == "BUY":
        sl = price - 1.5 * volatility
        targets = [price + volatility, price + 2 * volatility, price + 3 * volatility]
    else:
        sl = price + 1.5 * volatility
        targets = [price - volatility, price - 2 * volatility, price - 3 * volatility]

    # This is a volume/price activity proxy, NOT identified FII/DII trading.
    activity = "HIGH VOLUME" if ind5["volume_ratio"] >= 1.5 else "NORMAL VOLUME"
    return {
        "symbol": instrument["symbol"], "tradingsymbol": instrument["tradingsymbol"],
        "signal": label, "side": side, "score": combined,
        "price": price, "entry": price, "sl": sl,
        "targets": targets, "rsi": ind5["rsi"],
        "volume_ratio": ind5["volume_ratio"], "activity": activity,
        "support": ind5["support"], "resistance": ind5["resistance"],
        "trend_5m": "BULLISH" if score5 > 0 else "BEARISH",
        "trend_15m": "BULLISH" if score15 > 0 else "BEARISH",
        "candles": ind5["closes"],
    }
