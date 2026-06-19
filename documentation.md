# Platform Documentation

## 1. Project File Structure
The platform is structured into two completely decoupled components: a Python-based backend and a Next.js frontend. 

```text
Qode-Backtester/
│
├── backend/                        # Python / FastAPI Backend
│   ├── requirements.txt            # Python dependencies
│   ├── database.py                 # MySQL connection and SQLAlchemy setup
│   ├── models.py                   # Relational DB models (Stock, PriceData, FundamentalData)
│   ├── schemas.py                  # Pydantic schemas for data validation and API payloads
│   ├── data_fetcher.py             # Script to ingest OHLCV and fundamental data
│   ├── backtest_engine.py          # Core Pandas logic for running the simulation
│   └── main.py                     # FastAPI application and REST endpoints
│
├── frontend/                       # React / Next.js Frontend
│   ├── package.json
│   ├── tailwind.config.ts          # Tailwind styling configuration
│   ├── src/
│   │   ├── app/
│   │   │   ├── globals.css         # Global styles (custom dark theme, glassmorphism)
│   │   │   ├── layout.tsx          # Next.js root layout
│   │   │   └── page.tsx            # Main dashboard layout
│   │   └── components/
│   │       ├── BacktestForm.tsx    # Strategy configuration component
│   │       └── ResultsDashboard.tsx# Data visualization (Recharts) and trade logs
│
└── README.md                       # Setup and execution guide
```

---

## 2. Module Descriptions

### Backend Modules

**`database.py` & `models.py`**
- **Purpose**: Handles the data layer. `database.py` establishes the connection to the MySQL instance using `pymysql`. `models.py` defines the normalized schema. 
- **Design Choice**: Separated Price Data and Fundamental Data into distinct tables connected via Foreign Keys to the Stock table. This normalizes the data, allowing fast time-series queries for prices independently of sparsely updated fundamentals.

**`data_fetcher.py`**
- **Purpose**: Automates data ingestion. Iterates over a hardcoded universe of Nifty 100 Indian equities.
- **Design Choice**: Utilizes `yfinance` to fetch OHLCV data and trailing fundamental data (Market Cap, ROE, P/E). 

**`backtest_engine.py`**
- **Purpose**: The core simulation logic. 
- **Workflow**:
  1. Executes raw SQL queries to load data directly into Pandas DataFrames for performance.
  2. Pivots price data to create a time-series matrix of all available tickers.
  3. Iterates over prices day-by-day. When it hits a user-defined rebalance date (monthly, quarterly, yearly), it triggers the rebalance logic.
  4. Filters the universe based on user constraints (e.g., Market Cap > X).
  5. Ranks the remaining universe using a composite ranking system (summing ranks of multiple metrics).
  6. Calculates capital allocation based on the chosen sizing method (Equal, Market Cap, or Metric-weighted).
  7. Simulates buying/selling and tracks the equity curve, capturing max drawdown and calculating CAGR/Sharpe.

**`main.py` & `schemas.py`**
- **Purpose**: Exposes the engine via a REST API using FastAPI.
- **Design Choice**: `schemas.py` uses Pydantic to strictly validate the incoming JSON configuration from the frontend before it ever touches the engine, preventing runtime crashes from malformed requests.

### Frontend Modules

**`page.tsx`**
- **Purpose**: The main application entry point. Handles the global state and coordinates the API request to the backend.

**`BacktestForm.tsx`**
- **Purpose**: A dynamic form allowing users to append multiple filter rules and ranking criteria dynamically. It enforces structural constraints (e.g., date formats, numeric inputs).

**`ResultsDashboard.tsx`**
- **Purpose**: Renders the output. Utilizes `recharts` for interactive Area charts showing portfolio growth and drawdown depths. Implements a CSV export utility that encodes the JSON trade logs into a downloadable file directly in the browser.

---

## 3. Core Assumptions & Limitations

1. **Fundamental Data Temporal Accuracy (Lookahead Bias Prevention)**: 
   - *Assumption*: In a real-world scenario, fundamental data (like PAT or ROCE) is only available weeks after a quarter ends. 
   - *Handling*: The engine assumes that the fundamental data mapped to a specific date is the data that was *publicly available* on that exact date. The backtest engine strictly prevents future data leakage by filtering fundamentals where `date <= current_simulation_date` before making any trading decisions.
2. **Execution Price**:
   - *Assumption*: Trades are executed at the exact `Close` price of the rebalance date. In reality, slippage and market impact would alter this slightly.
3. **Missing Data**:
   - *Handling*: The engine uses forward-filling (`ffill`) for price data to handle trading halts or minor API gaps. If fundamental data is entirely missing for a stock during a rebalance period, that stock is safely ignored for that specific rebalance.
4. **Dividends and Splits**:
   - *Assumption*: We assume the price data fetched (e.g., from Yahoo Finance's `Close`) is already adjusted for splits and dividends.

---

## 4. Optional Features Implemented

The assignment listed several optional features. The following were successfully implemented:

1. **API Endpoints**: 
   - The entire backtest engine was built behind a robust, standalone REST API via FastAPI, allowing complete decoupling of the engine from the UI.
2. **Strategy Outputs**:
   - Implemented dynamic calculation and visualization of advanced metrics: CAGR, Sharpe Ratio, Max Drawdown, Equity Curve, and Top Winners/Losers.
3. **Advanced Export**:
   - Implemented a one-click CSV export of the entire simulated trade log execution history directly from the frontend UI.
