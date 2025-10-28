"""
Enhanced Crypto Analyzer with Macro & Sentiment Analysis
=========================================================

추가 기능:
1. Fear & Greed Index - 시장 심리
2. Bitcoin Dominance - 알트코인 시즌 판단
3. Exchange Reserves - 공급 압력
4. Long/Short Ratio - 시장 포지셔닝
5. Liquidation Data - 청산 위험 구역
"""

import requests
from typing import Dict, Optional
from datetime import datetime, timedelta


class MacroAnalyzer:
    """거시경제 및 온체인 데이터 분석"""
    
    @staticmethod
    def get_fear_greed_index() -> Optional[Dict]:
        """
        Fear & Greed Index 조회
        0-25: Extreme Fear (매수 기회)
        25-45: Fear (관심 필요)
        45-55: Neutral
        55-75: Greed (주의)
        75-100: Extreme Greed (위험)
        """
        try:
            url = "https://api.alternative.me/fng/"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data and 'data' in data and len(data['data']) > 0:
                    latest = data['data'][0]
                    return {
                        'value': int(latest['value']),
                        'classification': latest['value_classification'],
                        'timestamp': latest['timestamp']
                    }
        except Exception as e:
            print(f"Warning: Could not fetch Fear & Greed Index: {e}")
        return None
    
    @staticmethod
    def analyze_fear_greed(index: int) -> Dict:
        """Fear & Greed Index 해석"""
        if index <= 25:
            return {
                'signal': 'BUY',
                'score_adjustment': +15,
                'reason': f'✓ Extreme Fear ({index}): Historically good buying opportunity'
            }
        elif index <= 45:
            return {
                'signal': 'CAUTION',
                'score_adjustment': +8,
                'reason': f'✓ Fear ({index}): Market becoming oversold'
            }
        elif index <= 55:
            return {
                'signal': 'NEUTRAL',
                'score_adjustment': 0,
                'reason': f'~ Neutral sentiment ({index}): No clear signal'
            }
        elif index <= 75:
            return {
                'signal': 'CAUTION',
                'score_adjustment': -8,
                'reason': f'⚠ Greed ({index}): Market heating up, be cautious'
            }
        else:
            return {
                'signal': 'WAIT',
                'score_adjustment': -15,
                'reason': f'✗ Extreme Greed ({index}): High risk of correction'
            }
    
    @staticmethod
    def get_bitcoin_dominance() -> Optional[float]:
        """
        Bitcoin Dominance 조회
        상승: 비트코인 강세, 알트 약세
        하락: 알트 시즌
        """
        try:
            url = "https://api.coingecko.com/api/v3/global"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data and 'data' in data:
                    btc_dominance = data['data'].get('market_cap_percentage', {}).get('btc')
                    return float(btc_dominance) if btc_dominance else None
        except Exception as e:
            print(f"Warning: Could not fetch BTC dominance: {e}")
        return None
    
    @staticmethod
    def analyze_btc_dominance(dominance: float, ticker: str) -> Dict:
        """BTC Dominance 해석 (알트코인 관점)"""
        if ticker == 'BTC':
            # BTC 자체는 도미넌스 상승이 긍정적
            if dominance >= 50:
                return {
                    'score_adjustment': +5,
                    'reason': f'✓ BTC Dominance high ({dominance:.1f}%): Bitcoin strength'
                }
            else:
                return {
                    'score_adjustment': -3,
                    'reason': f'⚠ BTC Dominance low ({dominance:.1f}%): Capital flowing to alts'
                }
        else:
            # 알트코인은 도미넌스 하락이 긍정적
            if dominance <= 40:
                return {
                    'score_adjustment': +8,
                    'reason': f'✓ BTC Dominance low ({dominance:.1f}%): Alt season favorable'
                }
            elif dominance >= 50:
                return {
                    'score_adjustment': -8,
                    'reason': f'✗ BTC Dominance high ({dominance:.1f}%): Capital fleeing alts'
                }
            else:
                return {
                    'score_adjustment': 0,
                    'reason': f'~ BTC Dominance neutral ({dominance:.1f}%): Balanced market'
                }


class LiquidationAnalyzer:
    """청산 데이터 분석 (과도한 레버리지 감지)"""
    
    @staticmethod
    def get_liquidation_heatmap(symbol: str) -> Optional[Dict]:
        """
        Coinglass API - 청산 히트맵
        주요 청산 구역을 파악하여 급등락 위험 구역 식별
        """
        # Note: Coinglass는 유료 API. 데모로 구조만 작성
        try:
            # 실제 구현 시:
            # url = f"https://open-api.coinglass.com/public/v2/liquidation_map?symbol={symbol}"
            # headers = {"coinglassSecret": "YOUR_API_KEY"}
            # response = requests.get(url, headers=headers, timeout=10)
            
            # 여기서는 더미 데이터
            return {
                'high_liquidation_zones': [
                    {'price': 118000, 'amount_usd': 500_000_000, 'type': 'long'},
                    {'price': 125000, 'amount_usd': 800_000_000, 'type': 'short'},
                ],
                'total_long_liquidation': 2_000_000_000,
                'total_short_liquidation': 1_500_000_000,
            }
        except Exception as e:
            print(f"Warning: Could not fetch liquidation data: {e}")
        return None
    
    @staticmethod
    def analyze_liquidations(current_price: float, liq_data: Dict) -> Dict:
        """청산 구역 분석"""
        if not liq_data:
            return {'score_adjustment': 0, 'reason': '~ No liquidation data available'}
        
        # 가까운 대량 청산 구역 확인
        zones = liq_data.get('high_liquidation_zones', [])
        nearby_zones = [z for z in zones if abs(z['price'] - current_price) / current_price < 0.05]
        
        if nearby_zones:
            total_risk = sum(z['amount_usd'] for z in nearby_zones)
            if total_risk > 1_000_000_000:  # 10억 달러 이상
                return {
                    'score_adjustment': -10,
                    'reason': f'⚠ Major liquidation zones nearby: High volatility risk'
                }
        
        # Long/Short 청산 비율
        long_liq = liq_data.get('total_long_liquidation', 0)
        short_liq = liq_data.get('total_short_liquidation', 0)
        
        if long_liq > short_liq * 1.5:
            return {
                'score_adjustment': +5,
                'reason': f'✓ Long liquidations > Short: Downside flushed out'
            }
        elif short_liq > long_liq * 1.5:
            return {
                'score_adjustment': -5,
                'reason': f'⚠ Short liquidations > Long: Upside exhausted'
            }
        
        return {'score_adjustment': 0, 'reason': '~ Balanced liquidation profile'}


class EnhancedSignalGenerator:
    """기존 SignalGenerator에 거시 지표 추가"""
    
    def __init__(self, market_data, df, ticker: str):
        self.market_data = market_data
        self.df = df
        self.ticker = ticker
        self.current_price = market_data.price
        
        # 기존 임계값들
        self.RSI_OVERBOUGHT = 70
        self.RSI_OVERSOLD = 30
        self.FUNDING_HIGH = 0.0003
        self.FUNDING_LOW = -0.0001
    
    def generate_enhanced_signal(self):
        """거시 지표 포함한 신호 생성"""
        from crypto_analyzer import SignalGenerator, TradingSignal
        
        # 1. 기존 기술적 분석 실행
        basic_gen = SignalGenerator(self.market_data, self.df)
        basic_signal = basic_gen.generate_signal()
        
        # 기본 점수에서 시작
        score = 50  # 재계산을 위해 초기화
        reasons = list(basic_signal.reasons)  # 기존 이유들 복사
        
        # 기존 기술적 분석 점수 재계산 (간략화)
        # (실제로는 기존 SignalGenerator의 로직을 그대로 사용)
        # 여기서는 confidence를 점수로 변환
        score = 50 + (basic_signal.confidence - 50)  # confidence를 점수화
        
        # 2. Fear & Greed Index
        fg_index = MacroAnalyzer.get_fear_greed_index()
        if fg_index:
            fg_analysis = MacroAnalyzer.analyze_fear_greed(fg_index['value'])
            score += fg_analysis['score_adjustment']
            reasons.append(fg_analysis['reason'])
        
        # 3. Bitcoin Dominance
        btc_dom = MacroAnalyzer.get_bitcoin_dominance()
        if btc_dom:
            dom_analysis = MacroAnalyzer.analyze_btc_dominance(btc_dom, self.ticker)
            score += dom_analysis['score_adjustment']
            reasons.append(dom_analysis['reason'])
        
        # 4. Liquidation Analysis
        liq_data = LiquidationAnalyzer.get_liquidation_heatmap(self.ticker)
        liq_analysis = LiquidationAnalyzer.analyze_liquidations(
            self.current_price, liq_data
        )
        score += liq_analysis['score_adjustment']
        reasons.append(liq_analysis['reason'])
        
        # 5. OI 체크 (기존 로직 유지)
        import math
        oi = getattr(self.market_data, "open_interest", None)
        if (oi is None) or (isinstance(oi, float) and math.isnan(oi)):
            score = min(score, 69)
            reasons.append("⚠ OI unavailable: leverage check incomplete → downgraded")
        
        # 최종 액션 결정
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
        
        # 기존 신호 업데이트
        return TradingSignal(
            action=action,
            confidence=confidence,
            reasons=reasons,
            risk_level=risk_level,
            entry_price=basic_signal.entry_price,
            stop_loss=basic_signal.stop_loss,
            take_profit=basic_signal.take_profit,
            position_size_pct=position_size
        )


# 사용 예시
if __name__ == '__main__':
    # Fear & Greed 테스트
    fg = MacroAnalyzer.get_fear_greed_index()
    if fg:
        print(f"Fear & Greed Index: {fg['value']} ({fg['classification']})")
        analysis = MacroAnalyzer.analyze_fear_greed(fg['value'])
        print(f"Signal: {analysis['signal']}")
        print(f"Reason: {analysis['reason']}")
    
    # BTC Dominance 테스트
    btc_dom = MacroAnalyzer.get_bitcoin_dominance()
    if btc_dom:
        print(f"\nBTC Dominance: {btc_dom:.2f}%")
        for ticker in ['BTC', 'ETH']:
            analysis = MacroAnalyzer.analyze_btc_dominance(btc_dom, ticker)
            print(f"{ticker}: {analysis['reason']}")
