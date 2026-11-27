# OKX QUANT V1

獨立 PWA + Python 後端行情掃描器。V1 僅使用 OKX 公開行情，不會下單、不需要 API 金鑰。
策略：1H EMA 趨勢 + 15M 回踩 + 5M 收盤確認。掃描服務在伺服器持續執行；iPhone PWA 是監控與人工確認介面。

## 重要限制
- 本專案是可執行的 V1 起始專案，不是已部署的雲端服務，也沒有保證盈利。
- V1 不會自動送單。按「確認」只會記錄人工確認，不會在 OKX 建立訂單。
- V1 訊號是 K 線策略，沒有 Footprint/CVD/Heatmap。
- 初始風險參數是策略計畫值；下單數量為估算，尚未納入你的實際 VIP 手續費等級、資金費率與實際滑價。
- 上線前請先使用模擬環境並自行檢查 OKX 合約規格、地區規範及交易風險。

## 本機啟動（Docker）
1. 安裝 Docker Desktop。
2. 複製 `.env.example` 為 `.env`（預設值可先使用）。
3. 執行：
   ```bash
   docker compose up --build
   ```
4. 開啟 `http://localhost:8000`。
5. iPhone 與電腦在同一網路時，可用電腦的區域網路 IP 開啟 `http://電腦IP:8000`。正式遠端使用需部署到 HTTPS 網域。

## 部署雲端
將整個專案部署到支援 Docker Compose 的 VPS。設定 HTTPS（例如 Caddy / Nginx + Let's Encrypt），再用 iPhone Safari 開啟 HTTPS 網址：
- 分享按鈕 → 加入主畫面。
- PWA 需要 HTTPS（localhost 開發例外）。
- 後端服務需持續運作，才能 24 小時掃描。
- 請限制管理介面存取；目前 V1 沒有登入系統，不應直接公開在網際網路。正式部署前請先加上登入、HTTPS、防火牆與速率限制。

## 設定
`.env` 可調整：
- `WATCHLIST`: OKX instId，預設 BTC-USDT-SWAP,ETH-USDT-SWAP,SOL-USDT-SWAP
- `RISK_PCT`: 單筆風險百分比，預設 0.5
- `MAX_DAILY_LOSS_PCT`: 每日最大虧損限制，預設 1.5
- `MAX_CONSECUTIVE_LOSSES`: 連續虧損停止次數，預設 2
- `SCAN_INTERVAL_SECONDS`: 掃描間隔，預設 60 秒

## 策略概要
- 1H：使用最近一根已收盤 1H K 線，EMA20/EMA50 判斷方向。
- 15M：最近一根已收盤 K 線回踩 EMA20，並以收盤價突破前一根高/低點確認。
- 5M：最近一根已收盤 K 線方向確認。
- 停損：15M 最近 5 根已收盤 K 線結構極值 + 0.1 ATR 緩衝。
- TP1：1R；TP2：2.5R。
- 單筆風險預算顯示：模擬權益的 0.5%。V1 使用 `.env` 的 `PAPER_EQUITY_USDT` 作為示範權益。
- V1 不會自動計算可直接下單的 OKX 合約張數；OKX 不同合約有不同面值、最小張數與步進，必須讀取合約規格後才能安全計算。請勿直接把訊號卡上的風險預算當成精確實際虧損。
- V1 尚未有模擬持倉結算，因此連續虧損與每日虧損限制目前是規格規劃，尚未以已結算交易損益強制執行。

## API
- `GET /api/status` 系統狀態
- `GET /api/signals` 最近訊號
- `POST /api/signals/{id}/confirm` 記錄人工確認
- `POST /api/signals/{id}/dismiss` 忽略訊號
- `GET /api/health` 健康檢查

## 下一階段
V1.1：登入、用戶設定、回測引擎、模擬持倉逐根 K 線結算、推播。
V2：接入可靠的逐筆成交/訂單簿資料，建立 Delta、CVD、Footprint、吸收判斷；不可用普通 K 線偽造訂單流資料。
