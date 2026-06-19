# Qode Equity Backtesting Platform

An end-to-end backtesting platform for equity-based strategies.

## Features
- **Backend (FastAPI + Python)**: Pandas-powered engine simulating rebalances, portfolio construction, filters, and rankings without future data leakage.
- **Data Ingestion**: Automates fetching OHLCV and proxy fundamental data from Yahoo Finance for top Indian stocks (Nifty 100 universe).
- **Frontend (Next.js + Tailwind)**: A premium, dark-mode dashboard with configuration panels and dynamic charting.
- **Results Engine**: Calculates CAGR, Sharpe Ratio, Max Drawdown, lists top winners/losers, and trade execution logs with CSV export.

## Prerequisites
- Python 3.10+
- Node.js 18+
- MySQL (Running on `localhost:3306`)

## Setup Instructions

### 1. Database Setup
Create a MySQL database named `backtesting`:
```sql
CREATE DATABASE backtesting;
```
*(If your credentials differ from `root:root`, update the `DATABASE_URL` in `backend/database.py` or provide a `.env` file).*

### 2. Backend Setup
```bash
cd backend
python -m venv venv
# On Windows
.\venv\Scripts\Activate
# On Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Fetch Data
Run the data fetcher to populate the database with historical data (this may take a few minutes as it respects API rate limits):
```bash
python data_fetcher.py
```

### 4. Start the Backend Server
```bash
uvicorn main:app --reload
```
The API will be available at `http://localhost:8000`.

### 5. Frontend Setup
Open a new terminal:
```bash
cd frontend
npm install
npm run dev
```
The application will be available at `http://localhost:3000`.

## Architecture Overview
- **Data Layer**: Relational data mapped via SQLAlchemy. Price data and fundamentals are separated for efficient temporal querying.
- **Engine**: The backtesting engine uses `pandas.merge_asof` to strictly join fundamental data published *before* the rebalance date, strictly preventing lookahead bias.
- **UI**: Next.js App Router for structure, Tailwind for glassmorphism aesthetics, Recharts for equity/drawdown visualization.

## Evaluation Demo
Record a 3-5 minute demo of running a few backtests (e.g. Equal weighted vs Market Cap weighted, filtering by ROCE > 15). Show the equity curve changing, highlight the drawdown chart, and demonstrate the CSV export.
