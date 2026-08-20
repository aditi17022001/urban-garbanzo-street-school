# Street School — Real Data Backend

This is a tiny Flask server that fetches **real historical NSE stock prices**
via `yfinance` (Yahoo Finance's unofficial but widely-used data source) and
serves them to the Risk Lab in `street_school.html`.

## Why this exists
`street_school.html` is a single static file — browsers can't call Yahoo
Finance directly (CORS), and even if they could, API secrets should never
live in client-side JavaScript. This backend solves both problems: it runs
locally, fetches the data server-side, and exposes a small JSON API your
HTML file can call.

## Setup (one time)

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

You should see it running on `http://127.0.0.1:5000`.

## Use it

Open `street_school.html` in your browser (double-click it, or serve it
with `python -m http.server` from its folder) and go to the **Risk Lab**
tab. Within a few seconds it will detect the backend and switch from
simulated to real data — watch for the badge in the Risk Lab header:

- 🟢 **LIVE DATA (yfinance)** — backend detected, using real historical NSE prices
- 🟡 **SIMULATED DATA** — backend not running (or unreachable), falling back safely

If the backend isn't running, the app doesn't crash — it just tells you
honestly which mode it's in. That fallback logic itself is worth
mentioning in an interview: it's a real engineering decision, not an
accident.

## Honesty note for placement / interviews

- This uses `yfinance`, which is **free and requires no broker account**,
  but it is an **unofficial** wrapper around Yahoo Finance and is not a
  licensed real-time data feed. Data is typically end-of-day / delayed,
  not tick-by-tick.
- If asked "is this real-time," the accurate answer is: **"It's real
  historical data, delayed — not tick-by-tick live. For genuine live
  WebSocket data I'd need a broker-partnered API like Zerodha Kite Connect
  (₹500/month) or Upstox, which requires a demat account and OAuth."**
  That's a stronger, more credible answer than overclaiming.

## Endpoints

- `GET /api/health` — quick check that the backend is up
- `GET /api/returns` — ~60 days of daily % returns for all 15 stocks + Nifty 50 (feeds beta/Sharpe/correlation)
- `GET /api/quote/<symbol>` — latest available quote for a single symbol, e.g. `/api/quote/RELIANCE.NS`
