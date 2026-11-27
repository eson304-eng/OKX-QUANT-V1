import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from .config import settings
from .db import init_db, add_signal, list_signals, update_signal
from .okx import candles
from .strategy import make_signal

last_scan = None
scan_errors = {}

async def scan_once():
    global last_scan
    for inst in settings.instruments:
        try:
            h1, m15, m5 = await asyncio.gather(
                candles(inst, "1H", 120),
                candles(inst, "15m", 120),
                candles(inst, "5m", 120)
            )
            sig = make_signal(inst, h1, m15, m5, settings.paper_equity_usdt, settings.risk_pct)
            if sig:
                add_signal(sig)
            scan_errors.pop(inst, None)
        except Exception as e:
            scan_errors[inst] = str(e)[:240]
    last_scan = datetime.now(timezone.utc).isoformat()

async def scanner_loop():
    while True:
        await scan_once()
        await asyncio.sleep(max(20, settings.scan_interval_seconds))

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    task = asyncio.create_task(scanner_loop())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass

app = FastAPI(title="OKX QUANT V1", version="1.0.0", lifespan=lifespan)
frontend = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=frontend), name="static")

@app.get("/")
async def index():
    return FileResponse(frontend / "index.html")

@app.get("/manifest.webmanifest")
async def manifest():
    return FileResponse(frontend / "manifest.webmanifest", media_type="application/manifest+json")

@app.get("/sw.js")
async def service_worker():
    return FileResponse(frontend / "sw.js", media_type="application/javascript")

@app.get("/api/health")
async def health():
    return {"ok": True, "version": "1.0.0"}

@app.get("/api/status")
async def status():
    return {
        "service": "OKX QUANT V1",
        "mode": "signal_only_manual_confirmation",
        "watchlist": settings.instruments,
        "last_scan": last_scan,
        "errors": scan_errors,
        "risk_pct": settings.risk_pct,
        "paper_equity_usdt": settings.paper_equity_usdt
    }

@app.get("/api/signals")
async def signals():
    return list_signals(100)

@app.post("/api/signals/{signal_id}/confirm")
async def confirm(signal_id: int):
    ok = update_signal(signal_id, "已人工確認（未下單）")
    if not ok:
        raise HTTPException(409, "訊號不存在或已處理")
    return {"ok": True, "message": "已記錄人工確認；V1 不會送出 OKX 訂單"}

@app.post("/api/signals/{signal_id}/dismiss")
async def dismiss(signal_id: int):
    ok = update_signal(signal_id, "已忽略")
    if not ok:
        raise HTTPException(409, "訊號不存在或已處理")
    return {"ok": True}
