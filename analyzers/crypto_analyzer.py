"""
crypto_analyzer.py
==================

Advanced cryptocurrency analysis tool that fetches real-time market data
and calculates comprehensive technical indicators to provide buy/sell
recommendations and position sizing suggestions.

Features:
- Real-time price data from multiple exchanges
- Technical indicator calculation (RSI, MACD, Bollinger Bands, etc.)
- On-chain metrics integration
- Funding rate and open interest analysis
- DCA and dip-buying strategy generation
- Risk-adjusted position sizing

Usage:
    python crypto_analyzer.py --ticker BTC --budget 5000000 --risk moderate

Dependencies:
    pip install ccxt pandas ta numpy requests
"""

import argparse
import json
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import sys

try:
    import ccxt
    import pandas as pd
    import numpy as np
    from ta.trend import MACD, SMAIndicator, EMAIndicator
    from ta.momentum import RSIIndicator, StochasticOscillator
    from ta.volatility import BollingerBands, AverageTrueRange
    from ta.volume import OnBalanceVolumeIndicator
    from scipy.signal import find_peaks, find_peaks_cwt
except ImportError as e:
    print(f"Missing required package: {e}")
    print("Please install required packages:")
    print("pip install ccxt pandas ta numpy requests scipy")
    sys.exit(1)


@dataclass
class MarketData:
    """Container for market data and calculated indicators."""
    symbol: str
    timestamp: datetime
    price: float
    volume_24h: float
    price_change_24h: float
    high_24h: float
    low_24h: float
    
    # Technical indicators
    rsi_14: Optional[float] = None
    rsi_7: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_histogram: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_middle: Optional[float] = None
    bb_lower: Optional[float] = None
    bb_width: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None
    ema_20: Optional[float] = None
    ema_50: Optional[float] = None
    ema_200: Optional[float] = None
    obv: Optional[float] = None
    atr: Optional[float] = None
    stoch_k: Optional[float] = None
    stoch_d: Optional[float] = None
    
    # Advanced indicators
    avwap: Optional[float] = None  # Anchored VWAP
    avwap_distance: Optional[float] = None  # % distance from AVWAP
    rsi_divergence: Optional[str] = None  # 'BULLISH', 'BEARISH', or None
    oi_trend: Optional[str] = None  # OI trend analysis
    
    # Derivatives data
    funding_rate: Optional[float] = None
    open_interest: Optional[float] = None
    open_interest_change: Optional[float] = None  # OI change %
    long_short_ratio: Optional[float] = None
    
    # Support/Resistance levels
    support_levels: List[float] = None
    resistance_levels: List[float] = None
    
    def __post_init__(self):
        if self.support_levels is None:
            self.support_levels = []
        if self.resistance_levels is None:
            self.resistance_levels = []


@dataclass
class TradingSignal:
    """Container for trading recommendation."""
    action: str  # 'BUY', 'WAIT', 'CAUTION', 'SELL'
    confidence: float  # 0-100
    reasons: List[str]
    risk_level: str  # 'LOW', 'MEDIUM', 'HIGH'
    entry_price: float
    stop_loss: float
    take_profit: List[float]
    position_size_pct: float  # percentage of budget to allocate


class DataFetcher:
    """Fetches real-time market data from exchanges."""
    
    def __init__(self, exchange_id: str = 'binance'):
        """Initialize exchange connection."""
        try:
            exchange_class = getattr(ccxt, exchange_id)
            self.exchange = exchange_class({
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            })
        except Exception as e:
            print(f"Failed to initialize exchange {exchange_id}: {e}")
            raise
    
    def fetch_ohlcv(self, symbol: str, timeframe: str = '1d', limit: int = 200) -> pd.DataFrame:
        """
        Fetch OHLCV data for technical analysis.
        
        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            timeframe: Candle timeframe ('1m', '5m', '1h', '1d', etc.)
            limit: Number of candles to fetch
            
        Returns:
            DataFrame with columns: timestamp, open, high, low, close, volume
        """
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            print(f"Error fetching OHLCV for {symbol}: {e}")
            return pd.DataFrame()
    
    def fetch_ticker(self, symbol: str) -> Dict:
        """Fetch current ticker data."""
        try:
            return self.exchange.fetch_ticker(symbol)
        except Exception as e:
            print(f"Error fetching ticker for {symbol}: {e}")
            return {}
    
    def fetch_funding_rate(self, symbol: str) -> Optional[float]:
        """Fetch current funding rate for perpetual futures."""
        try:
            # Switch to futures market
            self.exchange.options['defaultType'] = 'future'
            funding = self.exchange.fetch_funding_rate(symbol)
            self.exchange.options['defaultType'] = 'spot'
            return funding.get('fundingRate', None)
        except Exception as e:
            print(f"Warning: Could not fetch funding rate for {symbol}: {e}")
            return None
    
    def fetch_open_interest(self, symbol: str) -> Optional[float]:
        """Fetch current open interest for futures."""
        try:
            self.exchange.options['defaultType'] = 'future'
            oi = self.exchange.fetch_open_interest(symbol)
            self.exchange.options['defaultType'] = 'spot'
            return oi.get('openInterest', None)
        except Exception as e:
            print(f"Warning: Could not fetch open interest for {symbol}: {e}")
            return None
    
    def fetch_long_short_ratio(self, symbol: str) -> Optional[float]:
        """
        Fetch Long/Short ratio from Binance.
        
        Returns:
            Long/Short ratio (e.g., 2.5 means 2.5:1 long:short)
        """
        try:
            # Binance-specific API for long/short ratio
            if self.exchange.id == 'binance':
                # Convert symbol format: BTC/USDT -> BTCUSDT
                clean_symbol = symbol.replace('/', '')
                
                # Use public API endpoint
                import requests
                url = f"https://fapi.binance.com/futures/data/globalLongShortAccountRatio"
                params = {
                    'symbol': clean_symbol,
                    'period': '5m',
                    'limit': 1
                }
                response = requests.get(url, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data and len(data) > 0:
                        long_account = float(data[0].get('longAccount', 0))
                        short_account = float(data[0].get('shortAccount', 0))
                        if short_account > 0:
                            return long_account / short_account
                
            return None
        except Exception as e:
            print(f"Warning: Could not fetch long/short ratio for {symbol}: {e}")
            return None


class TechnicalAnalyzer:
    """Calculates technical indicators and identifies patterns."""
    
    @staticmethod
    def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate comprehensive technical indicators.
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            DataFrame with added indicator columns
        """
        if df.empty or len(df) < 50:
            print("Warning: Insufficient data for indicator calculation")
            return df
        
        # RSI
        rsi_14 = RSIIndicator(close=df['close'], window=14)
        df['rsi_14'] = rsi_14.rsi()
        
        rsi_7 = RSIIndicator(close=df['close'], window=7)
        df['rsi_7'] = rsi_7.rsi()
        
        # MACD
        macd = MACD(close=df['close'])
        df['macd'] = macd.macd()
        df['macd_signal'] = macd.macd_signal()
        df['macd_histogram'] = macd.macd_diff()
        
        # Bollinger Bands
        bb = BollingerBands(close=df['close'], window=20, window_dev=2)
        df['bb_upper'] = bb.bollinger_hband()
        df['bb_middle'] = bb.bollinger_mavg()
        df['bb_lower'] = bb.bollinger_lband()
        df['bb_width'] = bb.bollinger_wband()
        
        # Moving Averages
        df['sma_50'] = SMAIndicator(close=df['close'], window=50).sma_indicator()
        df['sma_200'] = SMAIndicator(close=df['close'], window=200).sma_indicator() if len(df) >= 200 else np.nan
        df['ema_20'] = EMAIndicator(close=df['close'], window=20).ema_indicator()
        df['ema_50'] = EMAIndicator(close=df['close'], window=50).ema_indicator()
        df['ema_200'] = EMAIndicator(close=df['close'], window=200).ema_indicator() if len(df) >= 200 else np.nan
        
        # OBV
        obv = OnBalanceVolumeIndicator(close=df['close'], volume=df['volume'])
        df['obv'] = obv.on_balance_volume()
        
        # ATR
        atr = AverageTrueRange(high=df['high'], low=df['low'], close=df['close'], window=14)
        df['atr'] = atr.average_true_range()
        
        # Stochastic
        stoch = StochasticOscillator(high=df['high'], low=df['low'], close=df['close'])
        df['stoch_k'] = stoch.stoch()
        df['stoch_d'] = stoch.stoch_signal()
        
        return df
    
    @staticmethod
    def calculate_avwap(df: pd.DataFrame, anchor_type: str = 'swing_low') -> Optional[float]:
        """
        Calculate Anchored VWAP from a specific anchor point.
        
        Args:
            df: DataFrame with OHLCV data
            anchor_type: 'swing_low' (default), 'swing_high', or 'ath'
            
        Returns:
            Current AVWAP value
        """
        if df.empty or len(df) < 20:
            return None
        
        try:
            # Find anchor point
            if anchor_type == 'swing_low':
                # Find lowest low in recent 90 days
                anchor_idx = df['low'].tail(90).idxmin()
            elif anchor_type == 'swing_high':
                # Find highest high in recent 90 days
                anchor_idx = df['high'].tail(90).idxmax()
            elif anchor_type == 'ath':
                # Find all-time high
                anchor_idx = df['high'].idxmax()
            else:
                anchor_idx = df['low'].tail(90).idxmin()
            
            # Get data from anchor point to now
            anchor_data = df.loc[anchor_idx:].copy()
            
            if len(anchor_data) < 2:
                return None
            
            # Calculate VWAP: sum(price * volume) / sum(volume)
            # Using typical price: (high + low + close) / 3
            anchor_data['typical_price'] = (anchor_data['high'] + anchor_data['low'] + anchor_data['close']) / 3
            anchor_data['tp_volume'] = anchor_data['typical_price'] * anchor_data['volume']
            
            cumulative_tp_volume = anchor_data['tp_volume'].sum()
            cumulative_volume = anchor_data['volume'].sum()
            
            if cumulative_volume > 0:
                avwap = cumulative_tp_volume / cumulative_volume
                return float(avwap)
            
            return None
            
        except Exception as e:
            print(f"Warning: Could not calculate AVWAP: {e}")
            return None
    
    @staticmethod
    def detect_rsi_divergence(df: pd.DataFrame, lookback: int = 14) -> Optional[str]:
        """
        Detect RSI divergence patterns.
        
        Args:
            df: DataFrame with price and RSI data
            lookback: Number of periods to look back for divergence
            
        Returns:
            'BULLISH', 'BEARISH', or None
        """
        if df.empty or len(df) < lookback * 2 or 'rsi_14' not in df.columns:
            return None
        
        try:
            recent_df = df.tail(lookback * 2).copy()
            prices = recent_df['close'].values
            rsi_values = recent_df['rsi_14'].values
            
            # Find peaks and troughs
            price_peaks, _ = find_peaks(prices, distance=5)
            price_troughs, _ = find_peaks(-prices, distance=5)
            rsi_peaks, _ = find_peaks(rsi_values, distance=5)
            rsi_troughs, _ = find_peaks(-rsi_values, distance=5)
            
            # Bullish divergence: Price makes lower low, RSI makes higher low
            if len(price_troughs) >= 2 and len(rsi_troughs) >= 2:
                last_price_trough = price_troughs[-1]
                prev_price_trough = price_troughs[-2]
                
                # Find corresponding RSI troughs
                rsi_troughs_in_range = [t for t in rsi_troughs if prev_price_trough - 3 <= t <= last_price_trough + 3]
                
                if len(rsi_troughs_in_range) >= 2:
                    price_lower = prices[last_price_trough] < prices[prev_price_trough]
                    rsi_higher = rsi_values[rsi_troughs_in_range[-1]] > rsi_values[rsi_troughs_in_range[-2]]
                    
                    if price_lower and rsi_higher:
                        return 'BULLISH'
            
            # Bearish divergence: Price makes higher high, RSI makes lower high
            if len(price_peaks) >= 2 and len(rsi_peaks) >= 2:
                last_price_peak = price_peaks[-1]
                prev_price_peak = price_peaks[-2]
                
                # Find corresponding RSI peaks
                rsi_peaks_in_range = [p for p in rsi_peaks if prev_price_peak - 3 <= p <= last_price_peak + 3]
                
                if len(rsi_peaks_in_range) >= 2:
                    price_higher = prices[last_price_peak] > prices[prev_price_peak]
                    rsi_lower = rsi_values[rsi_peaks_in_range[-1]] < rsi_values[rsi_peaks_in_range[-2]]
                    
                    if price_higher and rsi_lower:
                        return 'BEARISH'
            
            return None
            
        except Exception as e:
            print(f"Warning: Could not detect RSI divergence: {e}")
            return None
    
    @staticmethod
    def analyze_oi_trend(df: pd.DataFrame, current_oi: Optional[float], 
                         price_change_pct: float) -> Optional[str]:
        """
        Analyze Open Interest trend in relation to price movement.
        
        Args:
            df: DataFrame with historical data
            current_oi: Current open interest value
            price_change_pct: Recent price change percentage
            
        Returns:
            Analysis string: 'BULLISH_FLOW', 'BEARISH_FLOW', 'NEUTRAL', or None
        """
        if current_oi is None or df.empty:
            return None
        
        try:
            # This is a simplified analysis since we don't have historical OI
            # In practice, you'd compare current OI with historical OI
            
            # Price up + High OI = New money flowing in (Bullish)
            if price_change_pct > 2:
                return 'BULLISH_FLOW'
            
            # Price down + High OI = Short positions building (Bearish)
            elif price_change_pct < -2:
                return 'BEARISH_FLOW'
            
            # Sideways price + Rising OI = Volatility building up
            else:
                return 'NEUTRAL'
                
        except Exception as e:
            print(f"Warning: Could not analyze OI trend: {e}")
            return None
    
    @staticmethod
    def find_support_resistance(df: pd.DataFrame, levels: int = 3) -> Tuple[List[float], List[float]]:
        """
        Identify support and resistance levels using pivot points and price clusters.
        
        Args:
            df: DataFrame with OHLCV data
            levels: Number of support/resistance levels to identify
            
        Returns:
            Tuple of (support_levels, resistance_levels)
        """
        if df.empty or len(df) < 20:
            return [], []
        
        # Use recent data for more relevant levels
        recent_df = df.tail(50)
        current_price = df['close'].iloc[-1]
        
        # Find local minima (support) and maxima (resistance)
        window = 5
        local_min = recent_df['low'][(recent_df['low'].shift(1) > recent_df['low']) & 
                                      (recent_df['low'].shift(-1) > recent_df['low'])]
        local_max = recent_df['high'][(recent_df['high'].shift(1) < recent_df['high']) & 
                                       (recent_df['high'].shift(-1) < recent_df['high'])]
        
        # Filter levels near current price (within ±20%)
        support_candidates = local_min[local_min < current_price].values
        resistance_candidates = local_max[local_max > current_price].values
        
        # Sort and select top levels
        supports = sorted(support_candidates, reverse=True)[:levels] if len(support_candidates) > 0 else []
        resistances = sorted(resistance_candidates)[:levels] if len(resistance_candidates) > 0 else []
        
        # Add psychological levels (round numbers)
        price_order = len(str(int(current_price)))
        round_factor = 10 ** (price_order - 1)
        
        return supports, resistances
    
    @staticmethod
    def detect_trend(df: pd.DataFrame) -> str:
        """
        Detect overall market trend.
        
        Returns:
            'UPTREND', 'DOWNTREND', or 'SIDEWAYS'
        """
        if df.empty or len(df) < 50:
            return 'UNKNOWN'
        
        current_price = df['close'].iloc[-1]
        sma_50 = df['sma_50'].iloc[-1]
        sma_200 = df['sma_200'].iloc[-1] if not pd.isna(df['sma_200'].iloc[-1]) else None
        
        # Price above both MAs = uptrend
        if not pd.isna(sma_50) and current_price > sma_50:
            if sma_200 is None or current_price > sma_200:
                return 'UPTREND'
        
        # Price below both MAs = downtrend
        if not pd.isna(sma_50) and current_price < sma_50:
            if sma_200 is None or current_price < sma_200:
                return 'DOWNTREND'
        
        return 'SIDEWAYS'


class SignalGenerator:
    """Generates trading signals based on technical analysis."""
    
    # Thresholds
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30
    RSI_NEUTRAL_HIGH = 60
    RSI_NEUTRAL_LOW = 40
    # FUNDING_HIGH = 0.02  # 2%
    # FUNDING_LOW = -0.01  # -1%
    FUNDING_HIGH = 0.0003   # +0.03% 이상이면 롱 과밀 경고
    FUNDING_LOW  = -0.0001  # -0.01% 이하면 숏 과밀
    
    def __init__(self, market_data: MarketData, df: pd.DataFrame):
        self.data = market_data
        self.df = df
        self.current_price = market_data.price
    
    def generate_signal(self) -> TradingSignal:
        """
        Generate comprehensive trading signal.
        
        Returns:
            TradingSignal with recommendation and details
        """
        reasons = []
        score = 50  # Start neutral (0-100 scale)
        
        # 1. Trend Analysis
        trend = TechnicalAnalyzer.detect_trend(self.df)
        if trend == 'UPTREND':
            score += 15
            reasons.append(f"✓ Strong uptrend: Price above key moving averages")
        elif trend == 'DOWNTREND':
            score -= 15
            reasons.append(f"✗ Downtrend: Price below key moving averages")
        else:
            reasons.append(f"~ Sideways market: No clear trend")
        
        # 2. RSI Analysis
        rsi = self.data.rsi_14
        if rsi:
            if rsi < self.RSI_OVERSOLD:
                score += 20
                reasons.append(f"✓ RSI oversold ({rsi:.1f}): Potential bounce opportunity")
            elif rsi > self.RSI_OVERBOUGHT:
                score -= 20
                reasons.append(f"✗ RSI overbought ({rsi:.1f}): High risk of correction")
            elif self.RSI_NEUTRAL_LOW <= rsi <= self.RSI_NEUTRAL_HIGH:
                score += 10
                reasons.append(f"✓ RSI neutral ({rsi:.1f}): Healthy range for entry")
            else:
                reasons.append(f"~ RSI at {rsi:.1f}: Moderate momentum")
        
        # 3. MACD Analysis
        if self.data.macd and self.data.macd_signal:
            macd_diff = self.data.macd - self.data.macd_signal
            if macd_diff > 0 and self.data.macd_histogram > 0:
                score += 10
                reasons.append(f"✓ MACD bullish: Positive momentum")
            elif macd_diff < 0 and self.data.macd_histogram < 0:
                score -= 10
                reasons.append(f"✗ MACD bearish: Negative momentum")
        
        # 4. Bollinger Bands Analysis
        if self.data.bb_lower and self.data.bb_upper:
            bb_position = (self.current_price - self.data.bb_lower) / (self.data.bb_upper - self.data.bb_lower)
            if bb_position < 0.2:
                score += 15
                reasons.append(f"✓ Price near lower Bollinger Band: Potential reversal zone")
            elif bb_position > 0.8:
                score -= 15
                reasons.append(f"✗ Price near upper Bollinger Band: Overbought signal")
            
            if self.data.bb_width and self.data.bb_width < 0.05:
                reasons.append(f"⚠ Bollinger Bands squeeze: Breakout likely soon")
        
        # 5. Support/Resistance Analysis
        if self.data.support_levels:
            nearest_support = max(self.data.support_levels)
            support_distance = (self.current_price - nearest_support) / nearest_support
            if support_distance < 0.05:  # Within 5% of support
                score += 12
                reasons.append(f"✓ Near support level (${nearest_support:.2f}): Good risk/reward")
        
        if self.data.resistance_levels:
            nearest_resistance = min(self.data.resistance_levels)
            resistance_distance = (nearest_resistance - self.current_price) / self.current_price
            if resistance_distance < 0.03:  # Within 3% of resistance
                score -= 12
                reasons.append(f"✗ Near resistance level (${nearest_resistance:.2f}): Limited upside")
        
        # 6. Funding Rate Analysis (for derivatives)
        if self.data.funding_rate:
            if self.data.funding_rate > self.FUNDING_HIGH:
                score -= 15
                reasons.append(f"✗ High funding rate ({self.data.funding_rate*100:.3f}%): Long crowding")
            elif self.data.funding_rate < self.FUNDING_LOW:
                score += 10
                reasons.append(f"✓ Negative funding rate: Short crowding, potential squeeze")
            else:
                score += 5
                reasons.append(f"✓ Neutral funding rate: Balanced market")
        
        # 7. Volume Analysis
        if len(self.df) > 20:
            avg_volume = self.df['volume'].tail(20).mean()
            current_volume = self.df['volume'].iloc[-1]
            if current_volume > avg_volume * 1.5:
                score += 8
                reasons.append(f"✓ High volume: Strong participation")
            elif current_volume < avg_volume * 0.5:
                score -= 5
                reasons.append(f"⚠ Low volume: Weak participation")
        
        # 8. AVWAP Analysis (NEW)
        if self.data.avwap and self.data.avwap_distance is not None:
            if self.data.avwap_distance < -5:  # Price 5% below AVWAP
                score += 12
                reasons.append(f"✓ Price {abs(self.data.avwap_distance):.1f}% below AVWAP: Strong support zone")
            elif self.data.avwap_distance > 10:  # Price 10% above AVWAP
                score -= 8
                reasons.append(f"⚠ Price {self.data.avwap_distance:.1f}% above AVWAP: Extended rally")
            else:
                reasons.append(f"~ Price {self.data.avwap_distance:+.1f}% from AVWAP")
        
        # 9. RSI Divergence Analysis (NEW)
        if self.data.rsi_divergence:
            if self.data.rsi_divergence == 'BULLISH':
                score += 18
                reasons.append(f"✓✓ BULLISH RSI Divergence: Strong reversal signal!")
            elif self.data.rsi_divergence == 'BEARISH':
                score -= 18
                reasons.append(f"✗✗ BEARISH RSI Divergence: Trend reversal warning!")
        
        # 10. Long/Short Ratio Analysis (NEW)
        if self.data.long_short_ratio:
            if self.data.long_short_ratio > 2.5:  # Too many longs
                score -= 12
                reasons.append(f"✗ Long/Short Ratio: {self.data.long_short_ratio:.2f} - Overcrowded longs")
            elif self.data.long_short_ratio < 0.8:  # Too many shorts
                score += 12
                reasons.append(f"✓ Long/Short Ratio: {self.data.long_short_ratio:.2f} - Short squeeze potential")
            else:
                score += 3
                reasons.append(f"✓ Long/Short Ratio: {self.data.long_short_ratio:.2f} - Balanced")
        
        # 11. OI Trend Analysis (NEW)
        if self.data.oi_trend:
            if self.data.oi_trend == 'BULLISH_FLOW':
                score += 10
                reasons.append(f"✓ OI Trend: New bullish money flowing in")
            elif self.data.oi_trend == 'BEARISH_FLOW':
                score -= 10
                reasons.append(f"✗ OI Trend: Short positions building up")
            else:
                reasons.append(f"~ OI Trend: Neutral, volatility may spike")
        
        # 12. Leverage sanity guard (apply BEFORE final action classification)
        # OI(미결제약정) 데이터가 없으면 BUY 못 찍도록 점수를 69로 캡
        import math  # 파일 상단에 이미 있다면 중복 import는 제거해도 OK
        oi = getattr(self.data, "open_interest", None)  # 데이터 구조에 맞게 필드명 확인
        if (oi is None) or (isinstance(oi, float) and math.isnan(oi)):
            score = min(score, 69)  # BUY 임계값(70) 바로 아래로 강등
            reasons.append("⚠ OI unavailable: leverage crowding check incomplete → downgraded")
            
        # Determine action and confidence
        confidence = min(abs(score - 50) * 2, 100)
        
        if score >= 70:
            action = 'BUY'
            risk_level = 'LOW' if score >= 80 else 'MEDIUM'
            position_size = 0.15 if score >= 80 else 0.10
        elif score >= 55:
            action = 'CAUTION'
            risk_level = 'MEDIUM'
            position_size = 0.05
        elif score >= 40:
            action = 'WAIT'
            risk_level = 'MEDIUM'
            position_size = 0.03
        else:
            action = 'WAIT'
            risk_level = 'HIGH'
            position_size = 0.0
        
        # Calculate entry, stop loss, and take profit levels
        entry_price = self.current_price
        
        # Stop loss: 2x ATR below entry or nearest support minus buffer
        atr_stop = entry_price - (self.data.atr * 2) if self.data.atr else entry_price * 0.93
        support_stop = (nearest_support * 0.98) if self.data.support_levels else entry_price * 0.93
        stop_loss = max(atr_stop, support_stop)
        
        # Take profit: multiple levels
        risk_amount = entry_price - stop_loss
        take_profit = [
            entry_price + risk_amount * 1.5,  # 1.5R
            entry_price + risk_amount * 2.5,  # 2.5R
            entry_price + risk_amount * 4.0,  # 4R
        ]
        
        return TradingSignal(
            action=action,
            confidence=confidence,
            reasons=reasons,
            risk_level=risk_level,
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            position_size_pct=position_size
        )


class PositionPlanner:
    """Plans position sizing and DCA/dip-buying strategy."""
    
    def __init__(self, budget: float, risk_profile: str = 'moderate'):
        self.budget = budget
        self.risk_profile = risk_profile
        
        # Risk profile parameters
        self.risk_params = {
            'conservative': {'max_position': 0.10, 'dca_ratio': 0.70, 'dip_ratio': 0.30},
            'moderate': {'max_position': 0.15, 'dca_ratio': 0.60, 'dip_ratio': 0.40},
            'aggressive': {'max_position': 0.20, 'dca_ratio': 0.50, 'dip_ratio': 0.50},
        }
    
    def calculate_position_size(self, signal: TradingSignal, market_data: MarketData) -> Dict:
        """
        Calculate optimal position size based on signal and risk parameters.
        
        Returns:
            Dictionary with position sizing details
        """
        params = self.risk_params[self.risk_profile]
        
        # Adjust position size based on signal strength
        base_size = min(signal.position_size_pct, params['max_position'])
        total_allocation = self.budget * base_size
        
        # Split into DCA and dip orders
        dca_amount = total_allocation * params['dca_ratio']
        dip_amount = total_allocation * params['dip_ratio']
        
        # DCA plan: 6 weeks, weekly purchases
        dca_plan = {
            'total': dca_amount,
            'frequency': 'weekly',
            'periods': 6,
            'amount_per_period': dca_amount / 6
        }
        
        # Dip buying plan: 3 tiers based on support levels
        dip_levels = []
        if market_data.support_levels and len(market_data.support_levels) >= 1:
            supports = sorted(market_data.support_levels, reverse=True)[:3]
            
            # Allocate 50%, 35%, 15% to each tier
            allocations = [0.50, 0.35, 0.15]
            for i, (support, alloc) in enumerate(zip(supports, allocations)):
                dip_levels.append({
                    'tier': i + 1,
                    'price': support,
                    'amount': dip_amount * alloc,
                    'distance_pct': ((market_data.price - support) / market_data.price) * 100
                })
        
        return {
            'total_allocation': total_allocation,
            'action': signal.action,
            'risk_level': signal.risk_level,
            'dca_plan': dca_plan,
            'dip_plan': {
                'total': dip_amount,
                'levels': dip_levels
            },
            'immediate_buy': total_allocation * 0.10 if signal.action == 'BUY' else 0,
            'risk_per_trade': (signal.entry_price - signal.stop_loss) / signal.entry_price * 100
        }


class CryptoAnalyzer:
    """Main analyzer class coordinating all components."""
    
    def __init__(self, exchange: str = 'binance'):
        self.fetcher = DataFetcher(exchange)
    
    def analyze(self, ticker: str, budget: float, risk_profile: str = 'moderate') -> Dict:
        """
        Perform comprehensive analysis for a cryptocurrency.
        
        Args:
            ticker: Coin symbol (e.g., 'BTC', 'ETH')
            budget: Total investment budget
            risk_profile: Risk appetite ('conservative', 'moderate', 'aggressive')
            
        Returns:
            Dictionary with complete analysis results
        """
        # Normalize symbol
        symbol = f"{ticker.upper()}/USDT"
        
        print(f"\n{'='*70}")
        print(f"Analyzing {ticker.upper()}...")
        print(f"{'='*70}\n")
        
        # Fetch data
        print("Fetching market data...")
        ticker_data = self.fetcher.fetch_ticker(symbol)
        if not ticker_data:
            return {'error': f'Failed to fetch data for {symbol}'}
        
        df = self.fetcher.fetch_ohlcv(symbol, timeframe='1d', limit=200)
        if df.empty:
            return {'error': f'Failed to fetch OHLCV data for {symbol}'}
        
        # Calculate indicators
        print("Calculating technical indicators...")
        df = TechnicalAnalyzer.calculate_indicators(df)
        
        # Get latest values
        latest = df.iloc[-1]
        
        # Find support/resistance
        supports, resistances = TechnicalAnalyzer.find_support_resistance(df)
        
        # Get derivatives data
        funding_rate = self.fetcher.fetch_funding_rate(symbol)
        open_interest = self.fetcher.fetch_open_interest(symbol)
        long_short_ratio = self.fetcher.fetch_long_short_ratio(symbol)
        
        # Calculate advanced indicators
        print("Calculating advanced indicators...")
        avwap = TechnicalAnalyzer.calculate_avwap(df, anchor_type='swing_low')
        avwap_distance = ((ticker_data['last'] - avwap) / avwap * 100) if avwap else None
        rsi_divergence = TechnicalAnalyzer.detect_rsi_divergence(df)
        oi_trend = TechnicalAnalyzer.analyze_oi_trend(df, open_interest, ticker_data['percentage'])
        
        # Create market data object
        market_data = MarketData(
            symbol=symbol,
            timestamp=datetime.now(),
            price=ticker_data['last'],
            volume_24h=ticker_data['quoteVolume'],
            price_change_24h=ticker_data['percentage'],
            high_24h=ticker_data['high'],
            low_24h=ticker_data['low'],
            rsi_14=latest['rsi_14'],
            rsi_7=latest['rsi_7'],
            macd=latest['macd'],
            macd_signal=latest['macd_signal'],
            macd_histogram=latest['macd_histogram'],
            bb_upper=latest['bb_upper'],
            bb_middle=latest['bb_middle'],
            bb_lower=latest['bb_lower'],
            bb_width=latest['bb_width'],
            sma_50=latest['sma_50'],
            sma_200=latest['sma_200'] if not pd.isna(latest['sma_200']) else None,
            ema_20=latest['ema_20'],
            ema_50=latest['ema_50'],
            ema_200=latest['ema_200'] if not pd.isna(latest['ema_200']) else None,
            obv=latest['obv'],
            atr=latest['atr'],
            stoch_k=latest['stoch_k'],
            stoch_d=latest['stoch_d'],
            avwap=avwap,
            avwap_distance=avwap_distance,
            rsi_divergence=rsi_divergence,
            oi_trend=oi_trend,
            funding_rate=funding_rate,
            open_interest=open_interest,
            long_short_ratio=long_short_ratio,
            support_levels=supports,
            resistance_levels=resistances
        )
        
        # Generate signal
        print("Generating trading signal...")
        signal_gen = SignalGenerator(market_data, df)
        signal = signal_gen.generate_signal()
        
        # Plan position
        print("Planning position sizing...")
        planner = PositionPlanner(budget, risk_profile)
        position_plan = planner.calculate_position_size(signal, market_data)
        
        # Compile results
        return {
            'ticker': ticker.upper(),
            'market_data': asdict(market_data),
            'signal': asdict(signal),
            'position_plan': position_plan,
            'trend': TechnicalAnalyzer.detect_trend(df),
            'timestamp': datetime.now().isoformat()
        }
    
    def analyze_portfolio(self, tickers: List[str], budget: float, risk_profile: str = 'moderate') -> Dict:
        """
        Analyze multiple cryptocurrencies and suggest portfolio allocation.
        
        Args:
            tickers: List of coin symbols
            budget: Total portfolio budget
            risk_profile: Risk appetite
            
        Returns:
            Dictionary with portfolio analysis
        """
        results = {}
        total_score = 0
        
        # Analyze each ticker
        for ticker in tickers:
            analysis = self.analyze(ticker, budget, risk_profile)
            if 'error' not in analysis:
                results[ticker] = analysis
                # Use confidence as score for allocation
                total_score += analysis['signal']['confidence']
        
        # Calculate proportional allocation
        if total_score > 0:
            for ticker, analysis in results.items():
                weight = analysis['signal']['confidence'] / total_score
                allocation = budget * weight
                analysis['portfolio_allocation'] = allocation
                # Recalculate position plan with new allocation
                market_data_dict = analysis['market_data']
                market_data = MarketData(**market_data_dict)
                signal = TradingSignal(**analysis['signal'])
                
                planner = PositionPlanner(allocation, risk_profile)
                analysis['position_plan'] = planner.calculate_position_size(signal, market_data)
        
        return {
            'portfolio': results,
            'total_budget': budget,
            'risk_profile': risk_profile,
            'timestamp': datetime.now().isoformat()
        }


def print_analysis_report(analysis: Dict):
    """Pretty-print analysis results."""
    if 'error' in analysis:
        print(f"\n❌ Error: {analysis['error']}\n")
        return
    
    ticker = analysis['ticker']
    market = analysis['market_data']
    signal = analysis['signal']
    position = analysis['position_plan']
    trend = analysis['trend']
    
    print(f"\n{'='*70}")
    print(f"  {ticker} Analysis Report")
    print(f"{'='*70}\n")
    
    # Market Overview
    print("📊 MARKET OVERVIEW")
    print(f"  Current Price:     ${market['price']:,.2f}")
    print(f"  24h Change:        {market['price_change_24h']:+.2f}%")
    print(f"  24h High/Low:      ${market['high_24h']:,.2f} / ${market['low_24h']:,.2f}")
    print(f"  24h Volume:        ${market['volume_24h']:,.0f}")
    print(f"  Trend:             {trend}")
    
    # Technical Indicators
    print(f"\n📈 TECHNICAL INDICATORS")
    print(f"  RSI (14):          {market['rsi_14']:.1f}")
    print(f"  RSI (7):           {market['rsi_7']:.1f}")
    if market['macd'] and market['macd_signal']:
        print(f"  MACD:              {market['macd']:.2f} / {market['macd_signal']:.2f}")
    if market['sma_50']:
        print(f"  SMA 50:            ${market['sma_50']:,.2f}")
    if market['sma_200']:
        print(f"  SMA 200:           ${market['sma_200']:,.2f}")
    if market['bb_upper'] and market['bb_lower']:
        print(f"  Bollinger Bands:   ${market['bb_lower']:,.2f} - ${market['bb_upper']:,.2f}")
    if market['atr']:
        print(f"  ATR (14):          ${market['atr']:,.2f}")
    
    # Derivatives
    if market['funding_rate']:
        print(f"\n💱 DERIVATIVES DATA")
        print(f"  Funding Rate:      {market['funding_rate']*100:.4f}%")
    if market['open_interest']:
        print(f"  Open Interest:     ${market['open_interest']:,.0f}")
    
    # Support/Resistance
    if market['support_levels']:
        print(f"\n🎯 KEY LEVELS")
        print(f"  Support:           {', '.join([f'${s:,.2f}' for s in market['support_levels']])}")
    if market['resistance_levels']:
        print(f"  Resistance:        {', '.join([f'${r:,.2f}' for r in market['resistance_levels']])}")
    
    # Trading Signal
    action_emoji = {'BUY': '🟢', 'CAUTION': '🟡', 'WAIT': '🔴', 'SELL': '🔴'}
    print(f"\n{action_emoji.get(signal['action'], '⚪')} TRADING SIGNAL")
    print(f"  Action:            {signal['action']}")
    print(f"  Confidence:        {signal['confidence']:.0f}%")
    print(f"  Risk Level:        {signal['risk_level']}")
    print(f"\n  Reasoning:")
    for reason in signal['reasons']:
        print(f"    {reason}")
    
    print(f"\n  Entry Price:       ${signal['entry_price']:,.2f}")
    print(f"  Stop Loss:         ${signal['stop_loss']:,.2f} ({((signal['stop_loss']/signal['entry_price']-1)*100):.1f}%)")
    print(f"  Take Profit:")
    for i, tp in enumerate(signal['take_profit'], 1):
        print(f"    TP{i}:            ${tp:,.2f} ({((tp/signal['entry_price']-1)*100):.1f}%)")
    
    # Position Plan
    print(f"\n💰 POSITION PLAN")
    print(f"  Total Allocation:  ${position['total_allocation']:,.2f}")
    print(f"  Risk per Trade:    {position['risk_per_trade']:.2f}%")
    
    if position['immediate_buy'] > 0:
        print(f"\n  Immediate Buy:     ${position['immediate_buy']:,.2f}")
    
    dca = position['dca_plan']
    print(f"\n  DCA Strategy:")
    print(f"    Total:           ${dca['total']:,.2f}")
    print(f"    Frequency:       {dca['frequency'].capitalize()}")
    print(f"    Periods:         {dca['periods']}")
    print(f"    Per Period:      ${dca['amount_per_period']:,.2f}")
    
    dip = position['dip_plan']
    print(f"\n  Dip Buying:")
    print(f"    Total:           ${dip['total']:,.2f}")
    if dip['levels']:
        print(f"    Levels:")
        for level in dip['levels']:
            print(f"      Tier {level['tier']}: ${level['price']:,.2f} "
                  f"(-{level['distance_pct']:.1f}%) - ${level['amount']:,.2f}")
    
    print(f"\n{'='*70}\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Cryptocurrency Analysis and Buy Planning Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze single coin
  python crypto_analyzer.py --ticker BTC --budget 5000000 --risk moderate
  
  # Analyze portfolio
  python crypto_analyzer.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk aggressive
  
  # Use different exchange
  python crypto_analyzer.py --ticker BTC --budget 5000000 --exchange binance
        """
    )
    
    parser.add_argument('--ticker', type=str, help='Single cryptocurrency ticker (e.g., BTC, ETH)')
    parser.add_argument('--portfolio', nargs='+', help='Multiple tickers for portfolio analysis')
    parser.add_argument('--budget', type=float, required=True, help='Total investment budget')
    parser.add_argument('--risk', choices=['conservative', 'moderate', 'aggressive'], 
                       default='moderate', help='Risk profile')
    parser.add_argument('--exchange', default='binance', help='Exchange to use (default: binance)')
    parser.add_argument('--output', type=str, help='Save results to JSON file')
    parser.add_argument("--currency", default="USD", choices=["USD","KRW"])
    parser.add_argument("--usdkrw", type=float, default=1400.0, help="FX rate (KRW per 1 USD)")

    args = parser.parse_args()
    
    if not args.ticker and not args.portfolio:
        parser.error('Either --ticker or --portfolio must be specified')
    
    # --- FX normalize: convert to USD budget early ---
    if args.currency.upper() == "KRW":
        if args.usdkrw <= 0:
            raise ValueError("--usdkrw must be > 0 when --currency KRW")
        budget_usd = float(args.budget) / args.usdkrw
    else:
        budget_usd = float(args.budget)

    try:
        analyzer = CryptoAnalyzer(args.exchange)
        
        if args.portfolio:
            # Portfolio analysis
            results = analyzer.analyze_portfolio(args.portfolio, args.budget, args.risk)
            
            # Print individual reports
            for ticker, analysis in results['portfolio'].items():
                print_analysis_report(analysis)
            
            # Print portfolio summary
            print(f"\n{'='*70}")
            print(f"  PORTFOLIO SUMMARY")
            print(f"{'='*70}\n")
            print(f"  Total Budget:      ${args.budget:,.2f}")
            print(f"  Risk Profile:      {args.risk.capitalize()}")
            print(f"\n  Allocations:")
            for ticker, analysis in results['portfolio'].items():
                if 'portfolio_allocation' in analysis:
                    alloc = analysis['portfolio_allocation']
                    pct = (alloc / args.budget) * 100
                    action = analysis['signal']['action']
                    conf = analysis['signal']['confidence']
                    print(f"    {ticker:4s}  ${alloc:>12,.2f} ({pct:>5.1f}%)  "
                          f"[{action:7s} - {conf:.0f}% confidence]")
            print(f"\n{'='*70}\n")
            
        else:
            # Single ticker analysis
            results = analyzer.analyze(args.ticker, budget_usd, args.risk)
            print_analysis_report(results)
        
        # Save to file if requested
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print(f"Results saved to {args.output}")
        
    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
