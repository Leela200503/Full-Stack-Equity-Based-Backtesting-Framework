import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from datetime import datetime
from models import Stock, PriceData, FundamentalData
from schemas import BacktestRequest, BacktestResponse, BacktestMetrics, ChartDataPoint, TradeLog

def run_backtest(db: Session, req: BacktestRequest) -> BacktestResponse:
    # 1. Fetch data from DB
    # We load price data and fundamental data into pandas dataframes
    
    # Using raw SQL for faster pandas loading
    query_prices = f"""
        SELECT p.date, s.ticker, p.close 
        FROM price_data p 
        JOIN stocks s ON p.stock_id = s.id 
        WHERE p.date >= '{req.start_date}' AND p.date <= '{req.end_date}'
    """
    df_prices = pd.read_sql(query_prices, db.bind)
    
    if df_prices.empty:
        raise ValueError("No price data found for the given date range.")
        
    df_prices['date'] = pd.to_datetime(df_prices['date'])
    df_prices = df_prices.pivot(index='date', columns='ticker', values='close')
    df_prices = df_prices.fillna(method='ffill') # Forward fill missing prices

    query_funds = f"""
        SELECT f.date, s.ticker, f.market_cap, f.roce, f.roe, f.pat, f.pe_ratio
        FROM fundamental_data f
        JOIN stocks s ON f.stock_id = s.id
    """
    df_funds = pd.read_sql(query_funds, db.bind)
    df_funds['date'] = pd.to_datetime(df_funds['date'])
    
    # 2. Setup Rebalancing Dates
    if req.rebalance_frequency == 'monthly':
        rebalance_dates = df_prices.resample('M').last().index
    elif req.rebalance_frequency == 'quarterly':
        rebalance_dates = df_prices.resample('Q').last().index
    elif req.rebalance_frequency == 'yearly':
        rebalance_dates = df_prices.resample('Y').last().index
    else:
        rebalance_dates = [df_prices.index[0]] # Just once
        
    # We also need the very first available date to enter positions
    if df_prices.index[0] not in rebalance_dates:
        rebalance_dates = df_prices.index[[0]].append(rebalance_dates)

    # 3. Simulate
    portfolio_value = req.initial_capital
    current_positions = {} # ticker -> shares
    cash = portfolio_value
    
    equity_curve = []
    trade_logs = []
    
    # To prevent future data leakage, we merge fundamental data using asof merge
    # This means for any date, we only see fundamental data published BEFORE that date
    
    df_funds = df_funds.sort_values('date')
    
    # Map for easy filtering
    op_map = {
        ">": lambda x, y: x > y,
        "<": lambda x, y: x < y,
        ">=": lambda x, y: x >= y,
        "<=": lambda x, y: x <= y,
        "==": lambda x, y: x == y
    }

    # Iterate through each trading day
    rebalance_idx = 0
    
    stock_returns = {} # To track top winners/losers
    
    for date, prices_today in df_prices.iterrows():
        # Check if today is a rebalance day
        is_rebalance = False
        if rebalance_idx < len(rebalance_dates) and date >= rebalance_dates[rebalance_idx]:
            is_rebalance = True
            rebalance_idx += 1
            
        # Calculate current portfolio value based on today's prices
        current_equity = cash
        for ticker, shares in current_positions.items():
            if pd.notna(prices_today.get(ticker)):
                current_equity += shares * prices_today[ticker]
        
        # Track highest equity for drawdown
        if len(equity_curve) > 0:
            max_eq = max([e.equity for e in equity_curve])
            dd = (current_equity - max_eq) / max_eq if max_eq > 0 else 0
        else:
            dd = 0
            
        equity_curve.append(ChartDataPoint(
            date=date.date(),
            equity=current_equity,
            drawdown=min(dd, 0)
        ))
            
        if is_rebalance:
            # Get latest fundamentals strictly BEFORE or ON this date
            # We iterate ticker by ticker since pandas merge_asof can be tricky with multiple tickers without proper index sorting
            
            available_tickers = prices_today.dropna().index.tolist()
            
            universe = []
            for t in available_tickers:
                f_data = df_funds[(df_funds['ticker'] == t) & (df_funds['date'] <= date)].tail(1)
                if not f_data.empty:
                    universe.append(f_data.iloc[0])
            
            if not universe:
                continue
                
            df_universe = pd.DataFrame(universe)
            
            # Apply Filters
            for f in req.filters:
                if f.metric in df_universe.columns:
                    mask = op_map[f.operator](df_universe[f.metric], f.value)
                    df_universe = df_universe[mask]
            
            if df_universe.empty:
                continue
                
            # Apply Ranking
            if req.ranking:
                # Composite rank
                df_universe['composite_rank'] = 0
                for r in req.ranking:
                    if r.metric in df_universe.columns:
                        ascending = r.order == 'ascending'
                        # Rank: 1 is best
                        df_universe[f'rank_{r.metric}'] = df_universe[r.metric].rank(ascending=ascending)
                        df_universe['composite_rank'] += df_universe[f'rank_{r.metric}']
                
                df_universe = df_universe.sort_values('composite_rank')
                
            # Select top N
            target_portfolio = df_universe.head(req.portfolio_size)
            
            if target_portfolio.empty:
                continue
            
            # Calculate Weights
            weights = {}
            if req.sizing_method == 'equal':
                w = 1.0 / len(target_portfolio)
                for t in target_portfolio['ticker']:
                    weights[t] = w
            elif req.sizing_method == 'market_cap':
                total_mcap = target_portfolio['market_cap'].sum()
                for _, row in target_portfolio.iterrows():
                    weights[row['ticker']] = row['market_cap'] / total_mcap if total_mcap > 0 else 0
            elif req.sizing_method == 'metric' and req.sizing_metric:
                metric = req.sizing_metric
                # Need to handle negative metrics. We'll clip to 0 for weight.
                vals = target_portfolio[metric].clip(lower=0)
                total_val = vals.sum()
                for _, row in target_portfolio.iterrows():
                    val = max(row[metric], 0)
                    weights[row['ticker']] = val / total_val if total_val > 0 else 0
            
            # Execute Trades
            # Sell everything not in new portfolio or adjust weights
            # To simplify, sell everything, then buy new weights
            
            for ticker, shares in current_positions.items():
                if pd.notna(prices_today.get(ticker)):
                    sell_price = prices_today[ticker]
                    cash += shares * sell_price
                    # Log trade
                    trade_logs.append(TradeLog(
                        date=date.date(),
                        ticker=ticker,
                        weight=0.0,
                        shares=-shares,
                        price=sell_price
                    ))
                    
                    if ticker not in stock_returns:
                        stock_returns[ticker] = {'buy': [], 'sell': []}
                    stock_returns[ticker]['sell'].append(sell_price)
                    
            current_positions = {}
            
            # Buy new portfolio
            total_equity_for_buy = cash
            for ticker, weight in weights.items():
                if weight > 0 and pd.notna(prices_today.get(ticker)):
                    allocated_cash = total_equity_for_buy * weight
                    buy_price = prices_today[ticker]
                    shares = allocated_cash / buy_price
                    current_positions[ticker] = shares
                    cash -= allocated_cash
                    
                    trade_logs.append(TradeLog(
                        date=date.date(),
                        ticker=ticker,
                        weight=weight,
                        shares=shares,
                        price=buy_price
                    ))
                    
                    if ticker not in stock_returns:
                        stock_returns[ticker] = {'buy': [], 'sell': []}
                    stock_returns[ticker]['buy'].append(buy_price)

    # 4. Calculate final metrics
    final_equity = equity_curve[-1].equity
    total_return = (final_equity / req.initial_capital) - 1
    
    # CAGR
    days = (df_prices.index[-1] - df_prices.index[0]).days
    years = days / 365.25
    cagr = (final_equity / req.initial_capital) ** (1 / years) - 1 if years > 0 else 0
    
    # Max Drawdown
    max_drawdown = min([e.drawdown for e in equity_curve])
    
    # Sharpe Ratio (Rough approx: daily returns)
    eq_series = pd.Series([e.equity for e in equity_curve])
    daily_returns = eq_series.pct_change().dropna()
    risk_free_rate = 0.05 # 5% annual
    daily_rf = risk_free_rate / 252
    excess_returns = daily_returns - daily_rf
    sharpe = np.sqrt(252) * excess_returns.mean() / excess_returns.std() if excess_returns.std() > 0 else 0
    
    metrics = BacktestMetrics(
        cagr=cagr,
        max_drawdown=max_drawdown,
        sharpe_ratio=sharpe,
        total_return=total_return
    )
    
    # Winners/Losers approximation
    wl = []
    for t, trades in stock_returns.items():
        if trades['buy'] and trades['sell']:
            avg_buy = sum(trades['buy']) / len(trades['buy'])
            avg_sell = sum(trades['sell']) / len(trades['sell'])
            ret = (avg_sell - avg_buy) / avg_buy if avg_buy > 0 else 0
            wl.append({'ticker': t, 'return': ret})
            
    wl = sorted(wl, key=lambda x: x['return'], reverse=True)
    top_winners = wl[:5]
    top_losers = wl[-5:] if len(wl) >= 5 else []

    return BacktestResponse(
        metrics=metrics,
        equity_curve=equity_curve,
        trade_logs=trade_logs,
        top_winners=top_winners,
        top_losers=top_losers
    )
