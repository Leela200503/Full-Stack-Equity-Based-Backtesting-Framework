from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from database import engine, get_db, Base
from models import Stock
from schemas import BacktestRequest, BacktestResponse
from backtest_engine import run_backtest

# Create tables if not exists
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Equity Backtesting API")

# Setup CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/tickers", response_model=List[str])
def get_tickers(db: Session = Depends(get_db)):
    stocks = db.query(Stock).all()
    return [s.ticker for s in stocks]

@app.post("/api/backtest", response_model=BacktestResponse)
def execute_backtest(req: BacktestRequest, db: Session = Depends(get_db)):
    try:
        response = run_backtest(db, req)
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error during backtest.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
