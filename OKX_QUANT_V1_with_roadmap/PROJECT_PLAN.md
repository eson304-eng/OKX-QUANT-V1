# OKX QUANT — Product & Development Plan

## Product goal
An independent OKX market-scanning and trade-planning web application. Desktop browser is the primary interface; layouts remain usable on mobile browsers. V1 is candle-based and requires a human to approve every entry. No exchange order is submitted by the V1 application.

## Product principles
- OKX public market data first; no API key required for market scanning.
- Closed candles only for signal generation. Never use an unfinished candle to confirm an entry.
- A signal is a trade plan, not a promise of profitability or a prediction with a guaranteed win rate.
- Separate signal generation, backtesting, paper execution, and live execution.
- No live trading until risk controls, contract sizing, authentication, audit logs, and user approval are implemented and tested.

## V1 scope
1. Responsive desktop/mobile web dashboard.
2. OKX public API integration for BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP.
3. Background scan service; configurable scan interval.
4. Candle strategy baseline: 1H EMA20/EMA50 trend; 15M EMA20 pullback and previous-candle breakout; 5M closed-candle direction confirmation.
5. Signal card: side, reference entry, stop, TP1, TP2, risk budget estimate, timestamp, and reasons.
6. Human confirm / dismiss actions stored as records only; neither action sends an order.
7. SQLite persistence and health/status endpoints.

## V1.1 — required before serious paper validation
- Historical backtest engine with fees, slippage, funding assumptions, and contract specifications.
- Walk-forward / out-of-sample split; prevent look-ahead bias and candle leakage.
- Paper-position lifecycle: entry, partial TP1, TP2, stop, timeout/invalidated setup, and fee accounting.
- Actual metrics from closed paper trades: trade count, win rate, expectancy in R, profit factor, max drawdown, average win/loss, consecutive losses.
- Enforced daily loss lock and consecutive-loss lock based on realized paper PnL.
- Risk-based contract sizing using OKX instrument metadata (ctVal, lotSz, minSz, tickSz); reject invalid sizes.
- Authentication, user settings, audit log, HTTPS deployment guidance, and push notifications.

## V2 — order-flow extension
- Add reliable trade prints and order-book snapshots/deltas from OKX WebSocket.
- Build footprint / bid-ask volume delta, CVD, order-book imbalance, liquidity heatmap, absorption and failed-auction signals.
- Keep order-flow features as confirmation filters first; do not silently alter the V1 baseline.
- Store raw/aggregated event data with timestamps and reconnect / gap detection.
- Backtest order-flow rules only where historical data quality supports it; label unavailable history clearly.

## Suggested architecture
- Frontend: responsive HTML/CSS/JS PWA shell.
- Backend: Python FastAPI.
- Market data adapter: OKX REST candles in V1; WebSocket trades/order book in V2.
- Strategy engine: deterministic, versioned rules with explicit candle-close timestamps.
- Storage: SQLite for local prototype; PostgreSQL for multi-user cloud deployment.
- Worker: background scanner with health heartbeat and retry/backoff.
- Deployment: Docker Compose on a VPS; HTTPS reverse proxy; authentication before public exposure.

## Acceptance criteria
- Dashboard works at desktop width and mobile width without horizontal overflow.
- Signals are generated only from fully closed candles and are deduplicated.
- Every signal includes the exact rule conditions and source candle timestamps.
- Confirm/dismiss actions are auditable and cannot create exchange orders.
- Backtest results are reproducible from a saved strategy version and parameter set.
- Paper risk locks are based on settled PnL, not merely configuration values.
- No win-rate threshold is advertised until supported by sufficient out-of-sample samples; always show sample count and uncertainty.

## Current starter status
The included V1 starter provides the FastAPI + SQLite + OKX public-candle scanner + responsive PWA shell and confirm/dismiss record endpoints. It is not yet a deployed cloud service. The historical backtest engine, paper-position settlement, enforced loss locks, authentication, and V2 order-flow data are not complete in this starter.
