import httpx

BASE = "https://www.okx.com"

async def candles(inst_id: str, bar: str, limit: int = 120):
    url = f"{BASE}/api/v5/market/candles"
    async with httpx.AsyncClient(timeout=12) as client:
        r = await client.get(url, params={"instId": inst_id, "bar": bar, "limit": str(limit)})
        r.raise_for_status()
        payload = r.json()
    if payload.get("code") != "0":
        raise RuntimeError(payload.get("msg", "OKX API error"))
    # OKX row: ts,o,h,l,c,vol,volCcy,volCcyQuote,confirm
    rows = payload.get("data", [])
    # Return chronological order; keep only confirmed candles (confirm == "1")
    parsed = []
    for row in reversed(rows):
        if len(row) >= 9 and row[8] == "1":
            parsed.append({
                "ts": int(row[0]), "open": float(row[1]), "high": float(row[2]),
                "low": float(row[3]), "close": float(row[4]), "volume": float(row[5])
            })
    return parsed
