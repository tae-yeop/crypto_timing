"""
시간 기반 패턴 분석
===================

1. 요일별 패턴 (주말 효과)
2. 월별 계절성
3. 반감기 사이클
4. 거래 시간대 분석
"""

from datetime import datetime, timedelta
import pandas as pd
from typing import Dict


class TemporalAnalyzer:
    """시간 기반 시장 패턴 분석"""
    
    @staticmethod
    def analyze_day_of_week_pattern(df: pd.DataFrame) -> Dict:
        """
        요일별 수익률 패턴 분석
        일반적으로 암호화폐는:
        - 월요일: 약세 경향 (주말 변동성 정리)
        - 화~목: 안정적
        - 금~일: 변동성 증가
        """
        if df.empty or len(df) < 50:
            return {'score_adjustment': 0, 'reason': '~ Insufficient data for day pattern'}
        
        df_copy = df.copy()
        df_copy['day_of_week'] = pd.to_datetime(df_copy['timestamp']).dt.dayofweek
        df_copy['returns'] = df_copy['close'].pct_change()
        
        # 요일별 평균 수익률
        day_returns = df_copy.groupby('day_of_week')['returns'].mean()
        
        current_day = datetime.now().weekday()
        current_day_avg = day_returns.get(current_day, 0)
        
        # 현재 요일의 역사적 성과
        if current_day_avg > 0.005:  # 0.5% 이상 평균 상승
            return {
                'score_adjustment': +5,
                'reason': f'✓ {["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][current_day]}: Historically positive day'
            }
        elif current_day_avg < -0.005:  # 0.5% 이상 평균 하락
            return {
                'score_adjustment': -5,
                'reason': f'⚠ {["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][current_day]}: Historically weak day'
            }
        
        return {'score_adjustment': 0, 'reason': '~ Day pattern neutral'}
    
    @staticmethod
    def analyze_halving_cycle(ticker: str) -> Dict:
        """
        비트코인 반감기 사이클 분석
        2024년 4월 반감기 이후 약 18개월이 상승장 피크
        """
        if ticker != 'BTC':
            return {'score_adjustment': 0, 'reason': '~ Halving cycle applies to BTC only'}
        
        # 반감기 날짜들
        halving_dates = [
            datetime(2012, 11, 28),
            datetime(2016, 7, 9),
            datetime(2020, 5, 11),
            datetime(2024, 4, 20),  # 4번째 반감기
        ]
        
        last_halving = halving_dates[-1]
        current_date = datetime.now()
        months_since_halving = (current_date - last_halving).days / 30
        
        # 반감기 후 6-18개월: 전통적 강세장
        if 6 <= months_since_halving <= 18:
            return {
                'score_adjustment': +10,
                'reason': f'✓ BTC Halving cycle: Month {months_since_halving:.0f} (sweet spot)'
            }
        # 반감기 후 18-24개월: 피크/조정 구간
        elif 18 < months_since_halving <= 24:
            return {
                'score_adjustment': -5,
                'reason': f'⚠ BTC Halving cycle: Month {months_since_halving:.0f} (late stage, caution)'
            }
        # 반감기 후 24개월+: 약세장 가능성
        elif months_since_halving > 24:
            return {
                'score_adjustment': -10,
                'reason': f'✗ BTC Halving cycle: Month {months_since_halving:.0f} (bear market risk)'
            }
        else:
            return {
                'score_adjustment': 0,
                'reason': f'~ BTC Halving cycle: Month {months_since_halving:.0f} (early stage)'
            }
    
    @staticmethod
    def analyze_month_seasonality(df: pd.DataFrame) -> Dict:
        """
        월별 계절성 분석
        역사적으로:
        - 1월, 4월, 10-11월: 강세 경향
        - 6-9월: 약세 경향 (여름 슬럼프)
        """
        if df.empty or len(df) < 100:
            return {'score_adjustment': 0, 'reason': '~ Insufficient data for monthly pattern'}
        
        df_copy = df.copy()
        df_copy['month'] = pd.to_datetime(df_copy['timestamp']).dt.month
        df_copy['returns'] = df_copy['close'].pct_change()
        
        month_returns = df_copy.groupby('month')['returns'].mean()
        
        current_month = datetime.now().month
        current_month_avg = month_returns.get(current_month, 0)
        
        # 강세 월
        strong_months = [1, 4, 10, 11]
        # 약세 월
        weak_months = [6, 7, 8, 9]
        
        if current_month in strong_months and current_month_avg > 0:
            return {
                'score_adjustment': +5,
                'reason': f'✓ Seasonality: {datetime.now().strftime("%B")} historically strong'
            }
        elif current_month in weak_months:
            return {
                'score_adjustment': -5,
                'reason': f'⚠ Seasonality: {datetime.now().strftime("%B")} historically weak (summer slump)'
            }
        
        return {'score_adjustment': 0, 'reason': '~ Monthly seasonality neutral'}
    
    @staticmethod
    def analyze_volatility_regime(df: pd.DataFrame) -> Dict:
        """
        변동성 체제 분석
        고변동성: 트레이딩 위험 증가
        저변동성: 브레이크아웃 대기
        """
        if df.empty or len(df) < 30:
            return {'score_adjustment': 0, 'reason': '~ Insufficient data for volatility regime'}
        
        # 30일 이동 표준편차
        returns = df['close'].pct_change()
        current_vol = returns.tail(30).std()
        historical_vol = returns.std()
        
        vol_ratio = current_vol / historical_vol if historical_vol > 0 else 1
        
        if vol_ratio > 1.5:
            return {
                'score_adjustment': -8,
                'reason': f'⚠ High volatility regime ({vol_ratio:.1f}x): Increased risk'
            }
        elif vol_ratio < 0.6:
            return {
                'score_adjustment': +3,
                'reason': f'✓ Low volatility regime ({vol_ratio:.1f}x): Breakout potential'
            }
        
        return {'score_adjustment': 0, 'reason': f'~ Normal volatility ({vol_ratio:.1f}x)'}


# 테스트
if __name__ == '__main__':
    import sys
    sys.path.append('/home/tyk/fin_agents/timing')
    from crypto_analyzer import DataFetcher, TechnicalAnalyzer
    
    fetcher = DataFetcher('binance')
    df = fetcher.fetch_ohlcv('BTC/USDT', timeframe='1d', limit=200)
    df = TechnicalAnalyzer.calculate_indicators(df)
    
    print("=== Temporal Analysis ===\n")
    
    # 요일 패턴
    day_pattern = TemporalAnalyzer.analyze_day_of_week_pattern(df)
    print(f"Day Pattern: {day_pattern['reason']}")
    
    # 반감기 사이클
    halving = TemporalAnalyzer.analyze_halving_cycle('BTC')
    print(f"Halving Cycle: {halving['reason']}")
    
    # 월별 계절성
    seasonality = TemporalAnalyzer.analyze_month_seasonality(df)
    print(f"Seasonality: {seasonality['reason']}")
    
    # 변동성 체제
    volatility = TemporalAnalyzer.analyze_volatility_regime(df)
    print(f"Volatility: {volatility['reason']}")
