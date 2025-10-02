from flask import Flask, jsonify, send_file, request
import yfinance as yf
import pandas as pd
import os

app = Flask(__name__)

@app.route("/portfolio")
def portfolio():
    # Hämta tickers från query-param
    tickers_param = request.args.get("tickers", "")
    tickers = [t.strip().upper() for t in tickers_param.split(",") if t.strip()]

    if not tickers:
        return jsonify({"error": "Ingen ticker angiven. Lovable måste skicka tickers."})

    stocks = []

    for t in tickers:
        try:
            # Historiska priser (1 månad, 1 vecka interval)
            df_hist = yf.download(t, period="1mo", interval="1wk", progress=False, threads=False, auto_adjust=False)
            price = round(float(df_hist["Close"].iloc[-1]), 2) if not df_hist.empty else None

            # Företagsinfo
            info = yf.Ticker(t).info
            name = info.get("shortName") or t

            stocks.append({
                "symbol": t,
                "name": name,
                "current_price_usd": price,
                "motivation": "",
                "recommended_amount": None
            })
        except Exception as e:
            # Om något går fel, lägg till aktien med price=None
            stocks.append({
                "symbol": t,
                "name": t,
                "current_price_usd": None,
                "motivation": "",
                "recommended_amount": None
            })

    # Skapa CSV
    csv_file = "portfolio.csv"
    df = pd.DataFrame(stocks)
    df.to_csv(csv_file, index=False)

    return jsonify({"stocks": stocks, "csv_download_url": "/download_csv"})

@app.route("/download_csv")
def download_csv():
    csv_file = "portfolio.csv"
    if os.path.exists(csv_file):
        return send_file(csv_file, as_attachment=True)
    else:
        return jsonify({"error": "CSV-fil finns inte. Kör /portfolio först."})

@app.route("/")
def home():
    return jsonify({"message": "Servern fungerar! Prova /portfolio?tickers=AAPL,TSLA"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
