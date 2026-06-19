from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Index
from sqlalchemy.orm import relationship
from database import Base

class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(50), unique=True, index=True)
    company_name = Column(String(255))
    sector = Column(String(100))

    prices = relationship("PriceData", back_populates="stock")
    fundamentals = relationship("FundamentalData", back_populates="stock")

class PriceData(Base):
    __tablename__ = "price_data"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), index=True)
    date = Column(Date, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)

    stock = relationship("Stock", back_populates="prices")

    __table_args__ = (
        Index('idx_stock_date', 'stock_id', 'date'),
    )

class FundamentalData(Base):
    __tablename__ = "fundamental_data"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), index=True)
    date = Column(Date, index=True) # Represents the date the data was recorded/available
    market_cap = Column(Float, nullable=True) # in Crores (INR)
    roce = Column(Float, nullable=True)       # Return on Capital Employed %
    roe = Column(Float, nullable=True)        # Return on Equity %
    pat = Column(Float, nullable=True)        # Profit After Tax
    pe_ratio = Column(Float, nullable=True)   # Price to Earnings

    stock = relationship("Stock", back_populates="fundamentals")

    __table_args__ = (
        Index('idx_fund_stock_date', 'stock_id', 'date'),
    )
