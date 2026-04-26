from pydantic import BaseModel, Field, model_validator
from typing import Literal, Optional, Union, List

# --- Indicator Parameter Models ---

class RSIParams(BaseModel):
    indicator: Literal["RSI"]
    period: int = Field(default=14, ge=2, le=100, description="Lookback window for RSI calculation")
    buy_threshold: float = Field(default=30.0, ge=1.0, le=49.0, description="Oversold level to trigger buy")
    sell_threshold: float = Field(default=70.0, ge=51.0, le=99.0, description="Overbought level to trigger sell")

class SMACrossoverParams(BaseModel):
    indicator: Literal["SMA_CROSSOVER"]
    fast_window: int = Field(default=10, ge=2, le=50, description="Fast moving average period")
    slow_window: int = Field(default=50, ge=10, le=200, description="Slow moving average period")

    @model_validator(mode="after")
    def check_windows(self):
        if self.fast_window >= self.slow_window:
            raise ValueError("fast_window must be strictly less than slow_window")
        return self

class BollingerBandsParams(BaseModel):
    indicator: Literal["BOLLINGER_BANDS"]
    period: int = Field(default=20, ge=5, le=100, description="Moving average period for the baseline")
    std_dev: float = Field(default=2.0, ge=1.0, le=5.0, description="Standard deviation multiplier for bands")

class MACDParams(BaseModel):
    indicator: Literal["MACD"]
    fast_period: int = Field(default=12, ge=2, le=50, description="Fast EMA period")
    slow_period: int = Field(default=26, ge=5, le=100, description="Slow EMA period")
    signal_period: int = Field(default=9, ge=2, le=50, description="Signal line smoothing period")

    @model_validator(mode="after")
    def check_periods(self):
        if self.fast_period >= self.slow_period:
            raise ValueError("fast_period must be strictly less than slow_period")
        return self

class ATRTrailingParams(BaseModel):
    indicator: Literal["ATR_TRAILING"]
    period: int = Field(default=14, ge=2, le=50, description="ATR lookback period for volatility measurement")
    multiplier: float = Field(default=3.0, ge=1.0, le=10.0, description="ATR multiplier for trailing stop width")
    ma_window: int = Field(default=20, ge=5, le=100, description="Trend filter moving average period")

# --- Top-Level Strategy Schema ---

StrategyParamsUnion = Union[RSIParams, SMACrossoverParams, BollingerBandsParams, MACDParams, ATRTrailingParams]

class StrategySchema(BaseModel):
    ticker: str = Field(..., description="The stock ticker symbol, e.g., BP.L or AAPL")
    strategy_params: StrategyParamsUnion = Field(
        ...,
        description="The specific technical indicator parameters",
        discriminator="indicator"
    )
    take_profit_pct: float = Field(default=5.0, ge=0.1, le=20.0, description="Take profit buffer percentage")
    stop_loss_pct: float = Field(default=5.0, ge=0.1, le=20.0, description="Stop loss buffer percentage")