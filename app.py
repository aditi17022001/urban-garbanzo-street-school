"""
Street School — Real Data Backend
-----------------------------------
Serves real historical NSE price data (via yfinance) to the Risk Lab,
so beta / Sharpe / correlation are computed from actual market history
instead of simulated random walks.

Run:
    pip install -r requirements.txt
    python app.py

Then open street_school.html in your browser — the Risk Lab will
auto-detect this backend on http://localhost:5000 and switch to
real data. If this isn't running, it falls back to simulated data
and tells you so honestly (see the badge in the Risk Lab header).
"""

from flask import Flask, jsonify
from flask_cors import CORS
import yfinance as yf

app = Flask(__name__)
CORS(app)  # allow the HTML file (opened via file:// or a local server) to call this

STOCKS = [
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS',
    'HINDUNILVR.NS', 'ITC.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'KOTAKBANK.NS',
    'LT.NS', 'AXISBANK.NS', 'WIPRO.NS', 'MARUTI.NS', 'SUNPHARMA.NS',
]
MARKET_INDEX = '^NSEI'  # Nifty 50
RETURN_WINDOW_DAYS = 60

# Only indices with confirmed, reliable Yahoo Finance tickers are included here.
# Sector indices (IT, Pharma, Auto, FMCG, Metal, Infra) have unreliable/uncertain
# Yahoo symbols, so they intentionally stay simulated in the frontend rather than
# risk silently serving wrong data under a "real" label.
RELIABLE_INDICES = {'^NSEI': 'NIFTY_50', '^NSEBANK': 'BANK_NIFTY'}


@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'source': 'yfinance'})


@app.route('/api/quotes')
def get_quotes():
    """
    Latest available (delayed, end-of-day) quote for every stock, plus
    Nifty 50 and Bank Nifty. Feeds the Terminal's watchlist/chart with
    real closing prices instead of pure random simulation.
    NOT tick-by-tick live — that requires a paid broker feed.
    """
    tickers = STOCKS + list(RELIABLE_INDICES.keys())
    result = {}
    try:
        data = yf.download(
            tickers, period='1y', interval='1d',
            group_by='ticker', progress=False, threads=True, auto_adjust=True
        )
        for t in tickers:
            try:
                df = data[t].dropna()
                if len(df) < 2:
                    continue
                last, prev = df.iloc[-1], df.iloc[-2]
                change = float(last['Close'] - prev['Close'])
                result[t] = {
                    'price': round(float(last['Close']), 2),
                    'prevClose': round(float(prev['Close']), 2),
                    'change': round(change, 2),
                    'changePct': round(change / float(prev['Close']) * 100, 2),
                    'open': round(float(last['Open']), 2),
                    'high': round(float(last['High']), 2),
                    'low': round(float(last['Low']), 2),
                    'volume': int(last['Volume']),
                    'week52High': round(float(df['High'].max()), 2),
                    'week52Low': round(float(df['Low'].min()), 2),
                }
            except Exception:
                continue  # this symbol falls back to simulated on the frontend
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    return jsonify(result)


@app.route('/api/returns')
def get_returns():
    """
    Returns daily % returns for the last ~60 trading days for every
    stock in STOCKS plus the Nifty 50 index (keyed as 'MARKET').
    This feeds beta, volatility, Sharpe, and the correlation matrix
    in the Risk Lab — with REAL historical prices, not random numbers.
    """
    tickers = STOCKS + [MARKET_INDEX]
    result = {}
    try:
        data = yf.download(
            tickers, period='4mo', interval='1d',
            group_by='ticker', progress=False, threads=True, auto_adjust=True
        )
        for t in tickers:
            key = 'MARKET' if t == MARKET_INDEX else t
            try:
                closes = data[t]['Close'].dropna()
                rets = closes.pct_change().dropna() * 100
                result[key] = [round(x, 3) for x in rets.tail(RETURN_WINDOW_DAYS).tolist()]
            except Exception:
                result[key] = []
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    return jsonify(result)


@app.route('/api/quote/<symbol>')
def get_quote(symbol):
    """Latest available quote for a single symbol (delayed, not tick-by-tick)."""
    try:
        t = yf.Ticker(symbol)
        info = t.fast_info
        return jsonify({
            'symbol': symbol,
            'price': info.last_price,
            'prevClose': info.previous_close,
            'open': info.open,
            'high': info.day_high,
            'low': info.day_low,
            'volume': info.last_volume,
            'week52High': info.year_high,
            'week52Low': info.year_low,
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
