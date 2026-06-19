from pydantic import BaseModel
from typing import List, Optional, Literal
from datetime import date

class FilterRule(BaseModel):
    metric: Literal["market_cap", "roce", "pat", "roe", "pe_ratio"]
    operator: Literal[">", "<", ">=", "<=", "=="]
    value: float

class RankRule(BaseModel):
    metric: Literal["market_cap", "roce", "pat", "roe", "pe_ratio"]
    order: Literal["ascending", "descending"]

class BacktestRequest(BaseModel):
    start_date: date
    end_date: date
    rebalance_frequency: Literal["monthly", "quarterly", "yearly"]
    portfolio_size: int
    sizing_method: Literal["equal", "market_cap", "metric"]
    sizing_metric: Optional[Literal["market_cap", "roce", "pat", "roe", "pe_ratio"]] = None
    filters: List[FilterRule] = []
    ranking: List[RankRule] = []
    initial_capital: float = 100000.0

class BacktestMetrics(BaseModel):
    cagr: float
    max_drawdown: float
    sharpe_ratio: float
    total_return: float

class TradeLog(BaseModel):
    date: date
    ticker: str
    weight: float
    shares: float
    price: float

class ChartDataPoint(BaseModel):
    date: date
    equity: float
    drawdown: float

class BacktestResponse(BaseModel):
    metrics: BacktestMetrics
    equity_curve: List[ChartDataPoint]
    trade_logs: List[TradeLog]
    top_winners: List[dict] # {ticker: "...", return: ...}
    top_losers: List[dict]
