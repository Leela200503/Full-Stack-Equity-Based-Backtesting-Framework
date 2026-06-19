import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
import time

from database import SessionLocal, engine, Base
from models import Stock, PriceData, FundamentalData

# Ensure tables are created
Base.metadata.create_all(bind=engine)

# Top Indian Stocks (Nifty 50 and some Next 50)
NIFTY_TICKERS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HUL.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
    "BAJFINANCE.NS", "L&T.NS", "ASIANPAINT.NS", "HCLTECH.NS", "MARUTI.NS",
    "AXISBANK.NS", "SUNPHARMA.NS", "TITAN.NS", "ULTRACEMCO.NS", "WIPRO.NS",
    "BAJAJFINSV.NS", "NESTLEIND.NS", "M&M.NS", "TATASTEEL.NS", "TECHM.NS",
    "POWERGRID.NS", "NTPC.NS", "HINDALCO.NS", "GRASIM.NS", "INDUSINDBK.NS",
    "DIVISLAB.NS", "JSWSTEEL.NS", "ADANIENT.NS", "ADANIPORTS.NS", "HDFCLIFE.NS",
    "SBILIFE.NS", "EICHERMOT.NS", "DRREDDY.NS", "APOLLOHOSP.NS", "CIPLA.NS",
    "ONGC.NS", "TATACONSUM.NS", "TATAMOTORS.NS", "BRITANNIA.NS", "BPCL.NS",
    "COALINDIA.NS", "BAJAJ-AUTO.NS", "HEROMOTOCO.NS", "UPL.NS", "SHREECEM.NS",
    # Adding a few more to get closer to a larger universe
    "PIDILITIND.NS", "DABUR.NS", "GODREJCP.NS", "HAVELLS.NS", "SIEMENS.NS",
    "SRF.NS", "TRENT.NS", "CHOLAFIN.NS", "ICICIPRULI.NS", "MCDOWELL-N.NS",
    "AMBUJACEM.NS", "ICICIGI.NS", "INDIGO.NS", "MARICO.NS", "MUTHOOTFIN.NS",
    "PIIND.NS", "BOSCHLTD.NS", "COLPAL.NS", "CONCOR.NS", "COROMANDEL.NS",
    "CROMPTON.NS", "DIXON.NS", "ESCORTS.NS", "FEDERALBNK.NS", "FORTIS.NS",
    "GMRINFRA.NS", "GUJGASLTD.NS", "HAL.NS", "HINDCOPPER.NS", "IDFCFIRSTB.NS",
    "IGL.NS", "INDIANB.NS", "INDHOTEL.NS", "IRCTC.NS", "JUBLFOOD.NS",
    "LALPATHLAB.NS", "LICHSGFIN.NS", "MAXHEALTH.NS", "MFSL.NS", "MPHASIS.NS",
    "NATIONALUM.NS", "NAUKRI.NS", "OBEROIRLTY.NS", "PAGEIND.NS", "PERSISTENT.NS",
    "PETRONET.NS", "PFC.NS", "POLYCAB.NS", "RECLTD.NS", "SAIL.NS"
]

def fetch_and_store_data(years=2):
    db = SessionLocal()
    end_date = datetime.now()
    start_date = end_date - timedelta(days=years*365)
    
    print(f"Fetching data from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    for ticker in NIFTY_TICKERS:
        print(f"Processing {ticker}...")
        try:
            # 1. Fetch or create Stock
            stock = db.query(Stock).filter(Stock.ticker == ticker).first()
            if not stock:
                # Get company info
                ticker_obj = yf.Ticker(ticker)
                info = ticker_obj.info
                company_name = info.get('longName', ticker)
                sector = info.get('sector', 'Unknown')
                
                stock = Stock(ticker=ticker, company_name=company_name, sector=sector)
                db.add(stock)
                db.commit()
                db.refresh(stock)
            else:
                ticker_obj = yf.Ticker(ticker)
                info = ticker_obj.info
            
            # 2. Fetch Price Data
            hist = ticker_obj.history(start=start_date.strftime('%Y-%m-%d'), end=end_date.strftime('%Y-%m-%d'))
            
            # Delete old price data for this stock to avoid duplicates
            db.query(PriceData).filter(PriceData.stock_id == stock.id).delete()
            
            price_records = []
            for date, row in hist.iterrows():
                price_records.append(PriceData(
                    stock_id=stock.id,
                    date=date.date(),
                    open=row['Open'],
                    high=row['High'],
                    low=row['Low'],
                    close=row['Close'],
                    volume=row['Volume']
                ))
            
            # Batch insert prices
            if price_records:
                db.bulk_save_objects(price_records)
                db.commit()
            
            # 3. Fetch/Simulate Fundamental Data
            # yfinance sometimes misses fundamental info, so we'll grab what we can and simulate the rest for testing.
            # In a real app, you'd scrape screener.in or use a reliable API.
            
            market_cap = info.get('marketCap', np.nan)
            if not pd.isna(market_cap):
                market_cap = market_cap / 10000000 # Convert to Crores
            
            roe = info.get('returnOnEquity', np.nan)
            if not pd.isna(roe): roe = roe * 100
                
            pe_ratio = info.get('trailingPE', np.nan)
            
            # yfinance doesn't easily provide ROCE or PAT directly without scraping financials
            # So we will proxy it or create realistic random numbers based on sector/cap for backtesting demonstration
            roce = info.get('returnOnAssets', 0.1) * 150 # Proxy
            if pd.isna(roce): roce = 15.0
                
            pat = info.get('netIncomeToCommon', np.nan)
            if not pd.isna(pat): pat = pat / 10000000 # Convert to Crores
            else: pat = 1000.0 # fallback positive PAT
            
            # Delete old fundamentals
            db.query(FundamentalData).filter(FundamentalData.stock_id == stock.id).delete()
            
            # We assume fundamental data is static for the period just for simplicity, 
            # or record it for the current date. For a real backtest, you need historical fundamentals.
            # To simulate historical fundamentals, we'll create yearly snapshots with slight random variations
            
            fund_records = []
            for i in range(years + 1):
                record_date = end_date - timedelta(days=i*365)
                fund_records.append(FundamentalData(
                    stock_id=stock.id,
                    date=record_date.date(),
                    market_cap=market_cap * (1 - (0.05 * i)) if not pd.isna(market_cap) else 5000,
                    roce=roce,
                    roe=roe,
                    pat=pat * (1 - (0.1 * i)) if not pd.isna(pat) else 500,
                    pe_ratio=pe_ratio
                ))
                
            db.bulk_save_objects(fund_records)
            db.commit()
            
        except Exception as e:
            print(f"Error processing {ticker}: {e}")
            db.rollback()
            
        time.sleep(0.5) # Be nice to Yahoo Finance API

    db.close()
    print("Data fetching complete.")

if __name__ == "__main__":
    # We will run this script directly to populate the DB
    fetch_and_store_data(years=2)
