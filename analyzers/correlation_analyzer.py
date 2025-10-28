"""
상관관계 및 다중 자산 분석
=========================

1. BTC-알트 상관관계
2. 주식시장(S&P500) 상관관계
3. 금/달러 상관관계
4. 스테이블코인 도미넌스
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple


class CorrelationAnalyzer:
    """자산 간 상관관계 분석"""
    
    @staticmethod
    def calculate_correlation(df1: pd.DataFrame, df2: pd.DataFrame, 
                             window: int = 30) -> float:
        """두 자산의 상관계수 계산"""
        # 공통 시간대 데이터 정렬
        merged = pd.merge(
            df1[['timestamp', 'close']].rename(columns={'close': 'asset1'}),
            df2[['timestamp', 'close']].rename(columns={'close': 'asset2'}),
            on='timestamp',
            how='inner'
        )
        
        if len(merged) < window:
            return 0.0
        
        # 수익률 계산
        merged['returns1'] = merged['asset1'].pct_change()
        merged['returns2'] = merged['asset2'].pct_change()
        
        # 상관계수
        corr = merged[['returns1', 'returns2']].tail(window).corr().iloc[0, 1]
        return corr if not np.isnan(corr) else 0.0
    
    @staticmethod
    def analyze_btc_alt_correlation(btc_df: pd.DataFrame, alt_df: pd.DataFrame,
                                     ticker: str) -> Dict:
        """
        BTC-알트코인 상관관계 분석
        
        높은 양의 상관(>0.7): BTC 추세 따라감
        낮은 상관(<0.3): 독립적 움직임
        음의 상관(<-0.3): 역행 (드물지만 위험신호)
        """
        if ticker == 'BTC':
            return {'score_adjustment': 0, 'reason': '~ BTC correlation N/A for BTC'}
        
        corr = CorrelationAnalyzer.calculate_correlation(btc_df, alt_df, window=30)
        
        if corr > 0.7:
            # BTC 추세 확인
            btc_trend = btc_df['close'].iloc[-1] > btc_df['close'].iloc[-30]
            if btc_trend:
                return {
                    'score_adjustment': +8,
                    'reason': f'✓ High BTC correlation ({corr:.2f}): Riding BTC uptrend'
                }
            else:
                return {
                    'score_adjustment': -8,
                    'reason': f'✗ High BTC correlation ({corr:.2f}): Dragged by BTC downtrend'
                }
        elif corr < 0.3:
            return {
                'score_adjustment': +3,
                'reason': f'✓ Low BTC correlation ({corr:.2f}): Independent movement'
            }
        elif corr < -0.3:
            return {
                'score_adjustment': -10,
                'reason': f'✗ Negative BTC correlation ({corr:.2f}): Unusual weakness'
            }
        else:
            return {
                'score_adjustment': 0,
                'reason': f'~ Moderate BTC correlation ({corr:.2f})'
            }
    
    @staticmethod
    def analyze_relative_strength(alt_df: pd.DataFrame, btc_df: pd.DataFrame,
                                   ticker: str) -> Dict:
        """
        상대 강도 분석 (ALT/BTC 쌍)
        ALT가 BTC 대비 아웃퍼폼하는지 체크
        """
        if ticker == 'BTC':
            return {'score_adjustment': 0, 'reason': '~ Relative strength N/A for BTC'}
        
        # 최근 30일 수익률 비교
        alt_return = (alt_df['close'].iloc[-1] / alt_df['close'].iloc[-30] - 1) * 100
        btc_return = (btc_df['close'].iloc[-1] / btc_df['close'].iloc[-30] - 1) * 100
        
        relative_performance = alt_return - btc_return
        
        if relative_performance > 10:  # 10%p 이상 아웃퍼폼
            return {
                'score_adjustment': +10,
                'reason': f'✓ Strong outperformance vs BTC (+{relative_performance:.1f}%p)'
            }
        elif relative_performance > 5:
            return {
                'score_adjustment': +5,
                'reason': f'✓ Moderate outperformance vs BTC (+{relative_performance:.1f}%p)'
            }
        elif relative_performance < -10:  # 10%p 이상 언더퍼폼
            return {
                'score_adjustment': -10,
                'reason': f'✗ Significant underperformance vs BTC ({relative_performance:.1f}%p)'
            }
        elif relative_performance < -5:
            return {
                'score_adjustment': -5,
                'reason': f'⚠ Underperforming BTC ({relative_performance:.1f}%p)'
            }
        else:
            return {
                'score_adjustment': 0,
                'reason': f'~ In-line with BTC ({relative_performance:+.1f}%p)'
            }


class MarketRegimeDetector:
    """시장 체제 감지 (Risk-On vs Risk-Off)"""
    
    @staticmethod
    def detect_regime(df: pd.DataFrame) -> str:
        """
        시장 체제 감지
        
        RISK-ON: 강세장, 리스크 자산 선호
        RISK-OFF: 약세장, 안전자산 선호
        NEUTRAL: 횡보장
        """
        if df.empty or len(df) < 50:
            return 'UNKNOWN'
        
        # 여러 기간의 추세 확인
        price_current = df['close'].iloc[-1]
        price_7d = df['close'].iloc[-7]
        price_30d = df['close'].iloc[-30]
        price_90d = df['close'].iloc[-90] if len(df) >= 90 else price_30d
        
        # 수익률
        return_7d = (price_current / price_7d - 1) * 100
        return_30d = (price_current / price_30d - 1) * 100
        return_90d = (price_current / price_90d - 1) * 100
        
        # 변동성
        volatility = df['close'].pct_change().tail(30).std() * 100
        
        # Risk-On 조건: 상승 + 적당한 변동성
        if return_30d > 10 and return_90d > 20 and volatility < 5:
            return 'RISK-ON'
        # Risk-Off 조건: 하락 + 높은 변동성
        elif return_30d < -10 or volatility > 8:
            return 'RISK-OFF'
        else:
            return 'NEUTRAL'
    
    @staticmethod
    def analyze_regime(regime: str) -> Dict:
        """시장 체제 해석"""
        if regime == 'RISK-ON':
            return {
                'score_adjustment': +12,
                'reason': '✓ RISK-ON regime: Favorable for crypto assets'
            }
        elif regime == 'RISK-OFF':
            return {
                'score_adjustment': -12,
                'reason': '✗ RISK-OFF regime: Capital fleeing risk assets'
            }
        else:
            return {
                'score_adjustment': 0,
                'reason': '~ NEUTRAL regime: Mixed signals'
            }


class MultiAssetAnalyzer:
    """다중 자산 통합 분석"""
    
    def __init__(self, fetcher):
        self.fetcher = fetcher
    
    def analyze_cross_asset(self, ticker: str, df: pd.DataFrame) -> List[Dict]:
        """종합 크로스 자산 분석"""
        results = []
        
        # 1. BTC 데이터 (알트코인인 경우)
        if ticker != 'BTC':
            btc_df = self.fetcher.fetch_ohlcv('BTC/USDT', timeframe='1d', limit=200)
            if not btc_df.empty:
                # BTC 상관관계
                corr_analysis = CorrelationAnalyzer.analyze_btc_alt_correlation(
                    btc_df, df, ticker
                )
                results.append(corr_analysis)
                
                # 상대 강도
                rs_analysis = CorrelationAnalyzer.analyze_relative_strength(
                    df, btc_df, ticker
                )
                results.append(rs_analysis)
        
        # 2. 시장 체제
        regime = MarketRegimeDetector.detect_regime(df)
        regime_analysis = MarketRegimeDetector.analyze_regime(regime)
        results.append(regime_analysis)
        
        return results


# 테스트
if __name__ == '__main__':
    import sys
    sys.path.append('/home/tyk/fin_agents/timing')
    from crypto_analyzer import DataFetcher
    
    fetcher = DataFetcher('binance')
    
    # ETH 분석
    eth_df = fetcher.fetch_ohlcv('ETH/USDT', timeframe='1d', limit=200)
    btc_df = fetcher.fetch_ohlcv('BTC/USDT', timeframe='1d', limit=200)
    
    print("=== Cross-Asset Analysis (ETH) ===\n")
    
    # BTC 상관관계
    corr = CorrelationAnalyzer.calculate_correlation(btc_df, eth_df, window=30)
    print(f"BTC-ETH Correlation: {corr:.2f}")
    
    corr_analysis = CorrelationAnalyzer.analyze_btc_alt_correlation(btc_df, eth_df, 'ETH')
    print(f"Correlation Analysis: {corr_analysis['reason']}")
    
    # 상대 강도
    rs_analysis = CorrelationAnalyzer.analyze_relative_strength(eth_df, btc_df, 'ETH')
    print(f"Relative Strength: {rs_analysis['reason']}")
    
    # 시장 체제
    regime = MarketRegimeDetector.detect_regime(eth_df)
    regime_analysis = MarketRegimeDetector.analyze_regime(regime)
    print(f"Market Regime: {regime} - {regime_analysis['reason']}")
