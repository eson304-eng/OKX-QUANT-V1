from datetime import datetime, timezone

def ema(values, period):
    if len(values) < period:
        return None
    alpha = 2 / (period + 1)
    value = sum(values[:period]) / period
    for x in values[period:]:
        value = alpha * x + (1-alpha) * value
    return value

def atr(candles, period=14):
    if len(candles) < period + 1:
        return None
    trs = []
    for i in range(1, len(candles)):
        c, p = candles[i], candles[i-1]
        trs.append(max(c["high"]-c["low"], abs(c["high"]-p["close"]), abs(c["low"]-p["close"])))
    if len(trs) < period:
        return None
    return sum(trs[-period:]) / period

def make_signal(inst, h1, m15, m5, equity, risk_pct):
    if len(h1) < 60 or len(m15) < 60 or len(m5) < 30:
        return None

    hclose = [x["close"] for x in h1]
    fast, slow = ema(hclose, 20), ema(hclose, 50)
    last_h = h1[-1]
    if fast is None or slow is None:
        return None
    bull = fast > slow and last_h["close"] > fast
    bear = fast < slow and last_h["close"] < fast

    closes = [x["close"] for x in m15]
    e20 = ema(closes, 20)
    a = atr(m15, 14)
    if e20 is None or a is None or a <= 0:
        return None

    cur, prev = m15[-1], m15[-2]
    recent = m15[-4:]
    touched_long = min(x["low"] for x in recent) <= e20 + 0.15*a
    touched_short = max(x["high"] for x in recent) >= e20 - 0.15*a

    c5 = m5[-1]
    # Confirm the 5m candle closes at the same boundary as the selected 15m candle.
    # OKX candle timestamps represent candle open time.
    if c5["ts"] != cur["ts"] + 10 * 60 * 1000:
        return None
    side = None
    reason = []
    if bull and touched_long and cur["close"] > e20 and cur["close"] > cur["open"] and cur["close"] > prev["high"] and c5["close"] > c5["open"]:
        side = "LONG"
        stop = min(x["low"] for x in m15[-5:]) - 0.1*a
        reason = ["1H EMA20 > EMA50 且收盤在 EMA20 上方", "15M 回踩 EMA20 後收盤突破前一根高點", "5M 最近已收盤 K 線收漲"]
    elif bear and touched_short and cur["close"] < e20 and cur["close"] < cur["open"] and cur["close"] < prev["low"] and c5["close"] < c5["open"]:
        side = "SHORT"
        stop = max(x["high"] for x in m15[-5:]) + 0.1*a
        reason = ["1H EMA20 < EMA50 且收盤在 EMA20 下方", "15M 反彈 EMA20 後收盤跌破前一根低點", "5M 最近已收盤 K 線收跌"]
    else:
        return None

    entry = cur["close"]
    distance = abs(entry-stop)
    if distance <= 0 or distance/entry > 0.012:
        return None

    risk_cash = equity * risk_pct / 100
    if side == "LONG":
        tp1, tp2 = entry + distance, entry + 2.5*distance
    else:
        tp1, tp2 = entry - distance, entry - 2.5*distance

    return {
        "instrument": inst,
        "side": side,
        "created_at": datetime.fromtimestamp(cur["ts"]/1000, tz=timezone.utc).isoformat(),
        "entry": round(entry, 8),
        "stop": round(stop, 8),
        "tp1": round(tp1, 8),
        "tp2": round(tp2, 8),
        "risk_usdt": round(risk_cash, 4),
        "reason": "；".join(reason)
    }
