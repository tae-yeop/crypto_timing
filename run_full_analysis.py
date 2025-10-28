#!/usr/bin/env python3
"""
통합 분석 실행 스크립트
======================

현재 crypto_analyzer.py + 추가 분석(Fear & Greed, 반감기 등) 통합 실행

사용법:
    python3 run_full_analysis.py --ticker BTC --budget 5000000
"""

import sys
import argparse
from datetime import datetime

# 기존 분석기 import
from crypto_analyzer import (
    CryptoAnalyzer, DataFetcher, TechnicalAnalyzer,
    MarketData, TradingSignal, SignalGenerator, PositionPlanner,
    print_analysis_report
)

# 추가 분석기 import
from enhanced_analyzer import MacroAnalyzer
from temporal_analyzer import TemporalAnalyzer
from correlation_analyzer import CorrelationAnalyzer, MarketRegimeDetector


class EnhancedCryptoAnalyzer(CryptoAnalyzer):
    """기존 분석기에 거시/시간/상관 분석 추가"""
    
    def analyze_enhanced(self, ticker: str, budget: float, risk_profile: str = 'moderate') -> dict:
        """
        완전한 분석 실행 (기존 + 추가 분석)
        """
        # 1. 기본 분석 실행
        print(f"\n{'='*70}")
        print(f"Enhanced Analysis for {ticker.upper()}")
        print(f"{'='*70}\n")
        
        basic_result = self.analyze(ticker, budget, risk_profile)
        
        if 'error' in basic_result:
            return basic_result
        
        # 2. 추가 분석 실행
        print("\n" + "="*70)
        print("Additional Market Analysis")
        print("="*70 + "\n")
        
        additional_analysis = {
            'macro': {},
            'temporal': {},
            'correlation': {},
            'score_adjustments': []
        }
        
        # 2.1 거시 분석
        print("📊 Macro & Sentiment Analysis...")
        
        # Fear & Greed Index
        fg_index = MacroAnalyzer.get_fear_greed_index()
        if fg_index:
            fg_analysis = MacroAnalyzer.analyze_fear_greed(fg_index['value'])
            additional_analysis['macro']['fear_greed'] = {
                'value': fg_index['value'],
                'classification': fg_index['classification'],
                'signal': fg_analysis['signal'],
                'reason': fg_analysis['reason'],
                'score_adjustment': fg_analysis['score_adjustment']
            }
            additional_analysis['score_adjustments'].append(fg_analysis['score_adjustment'])
            print(f"  Fear & Greed: {fg_index['value']} ({fg_index['classification']})")
            print(f"    {fg_analysis['reason']}")
        else:
            print("  ⚠️  Fear & Greed: Data unavailable")
        
        # BTC Dominance
        btc_dom = MacroAnalyzer.get_bitcoin_dominance()
        if btc_dom:
            dom_analysis = MacroAnalyzer.analyze_btc_dominance(btc_dom, ticker)
            additional_analysis['macro']['btc_dominance'] = {
                'value': btc_dom,
                'reason': dom_analysis['reason'],
                'score_adjustment': dom_analysis['score_adjustment']
            }
            additional_analysis['score_adjustments'].append(dom_analysis['score_adjustment'])
            print(f"  BTC Dominance: {btc_dom:.2f}%")
            print(f"    {dom_analysis['reason']}")
        else:
            print("  ⚠️  BTC Dominance: Data unavailable")
        
        # 2.2 시간 분석
        print(f"\n📅 Temporal Pattern Analysis...")
        
        df = self.fetcher.fetch_ohlcv(f"{ticker.upper()}/USDT", '1d', 200)
        
        # 반감기 사이클 (BTC만)
        if ticker.upper() == 'BTC':
            halving = TemporalAnalyzer.analyze_halving_cycle('BTC')
            additional_analysis['temporal']['halving_cycle'] = {
                'reason': halving['reason'],
                'score_adjustment': halving['score_adjustment']
            }
            additional_analysis['score_adjustments'].append(halving['score_adjustment'])
            print(f"  {halving['reason']}")
        
        # 요일 패턴
        day_pattern = TemporalAnalyzer.analyze_day_of_week_pattern(df)
        additional_analysis['temporal']['day_pattern'] = {
            'reason': day_pattern['reason'],
            'score_adjustment': day_pattern['score_adjustment']
        }
        additional_analysis['score_adjustments'].append(day_pattern['score_adjustment'])
        print(f"  {day_pattern['reason']}")
        
        # 월별 계절성
        seasonality = TemporalAnalyzer.analyze_month_seasonality(df)
        additional_analysis['temporal']['seasonality'] = {
            'reason': seasonality['reason'],
            'score_adjustment': seasonality['score_adjustment']
        }
        additional_analysis['score_adjustments'].append(seasonality['score_adjustment'])
        print(f"  {seasonality['reason']}")
        
        # 변동성 체제
        volatility = TemporalAnalyzer.analyze_volatility_regime(df)
        additional_analysis['temporal']['volatility_regime'] = {
            'reason': volatility['reason'],
            'score_adjustment': volatility['score_adjustment']
        }
        additional_analysis['score_adjustments'].append(volatility['score_adjustment'])
        print(f"  {volatility['reason']}")
        
        # 2.3 상관관계 분석 (알트코인만)
        if ticker.upper() != 'BTC':
            print(f"\n🔗 Correlation Analysis...")
            
            btc_df = self.fetcher.fetch_ohlcv('BTC/USDT', '1d', 200)
            
            # BTC 상관관계
            corr_analysis = CorrelationAnalyzer.analyze_btc_alt_correlation(
                btc_df, df, ticker
            )
            additional_analysis['correlation']['btc_correlation'] = {
                'reason': corr_analysis['reason'],
                'score_adjustment': corr_analysis['score_adjustment']
            }
            additional_analysis['score_adjustments'].append(corr_analysis['score_adjustment'])
            print(f"  {corr_analysis['reason']}")
            
            # 상대 강도
            rs_analysis = CorrelationAnalyzer.analyze_relative_strength(
                df, btc_df, ticker
            )
            additional_analysis['correlation']['relative_strength'] = {
                'reason': rs_analysis['reason'],
                'score_adjustment': rs_analysis['score_adjustment']
            }
            additional_analysis['score_adjustments'].append(rs_analysis['score_adjustment'])
            print(f"  {rs_analysis['reason']}")
        
        # 시장 체제
        regime = MarketRegimeDetector.detect_regime(df)
        regime_analysis = MarketRegimeDetector.analyze_regime(regime)
        additional_analysis['correlation']['market_regime'] = {
            'regime': regime,
            'reason': regime_analysis['reason'],
            'score_adjustment': regime_analysis['score_adjustment']
        }
        additional_analysis['score_adjustments'].append(regime_analysis['score_adjustment'])
        print(f"\n🌐 Market Regime: {regime}")
        print(f"  {regime_analysis['reason']}")
        
        # 3. 종합 점수 조정
        total_adjustment = sum(additional_analysis['score_adjustments'])
        original_confidence = basic_result['signal']['confidence']
        
        # 신뢰도 조정 (최소 0, 최대 100)
        adjusted_confidence = max(0, min(100, original_confidence + total_adjustment))
        
        # 액션 재평가
        adjusted_action = basic_result['signal']['action']
        if adjusted_confidence >= 70 and original_confidence < 70:
            adjusted_action = 'BUY'
        elif adjusted_confidence < 55 and original_confidence >= 55:
            adjusted_action = 'WAIT'
        
        additional_analysis['adjustment_summary'] = {
            'original_confidence': original_confidence,
            'total_adjustment': total_adjustment,
            'adjusted_confidence': adjusted_confidence,
            'original_action': basic_result['signal']['action'],
            'adjusted_action': adjusted_action
        }
        
        # 4. 결과 통합
        enhanced_result = basic_result.copy()
        enhanced_result['additional_analysis'] = additional_analysis
        enhanced_result['signal']['original_confidence'] = original_confidence
        enhanced_result['signal']['confidence'] = adjusted_confidence
        enhanced_result['signal']['original_action'] = basic_result['signal']['action']
        enhanced_result['signal']['action'] = adjusted_action
        
        return enhanced_result


def print_enhanced_report(result: dict):
    """강화된 분석 결과 출력"""
    
    # 기본 리포트 출력
    print_analysis_report(result)
    
    # 추가 분석 요약
    if 'additional_analysis' in result:
        additional = result['additional_analysis']
        
        print(f"\n{'='*70}")
        print(f"  ENHANCED ANALYSIS SUMMARY")
        print(f"{'='*70}\n")
        
        # 거시 분석
        if 'macro' in additional and additional['macro']:
            print("📊 MACRO & SENTIMENT")
            if 'fear_greed' in additional['macro']:
                fg = additional['macro']['fear_greed']
                print(f"  Fear & Greed: {fg['value']} ({fg['classification']})")
                print(f"    Signal: {fg['signal']}")
            if 'btc_dominance' in additional['macro']:
                dom = additional['macro']['btc_dominance']
                print(f"  BTC Dominance: {dom['value']:.2f}%")
        
        # 시간 분석
        if 'temporal' in additional and additional['temporal']:
            print(f"\n📅 TEMPORAL PATTERNS")
            for key, value in additional['temporal'].items():
                if 'reason' in value:
                    print(f"  {value['reason']}")
        
        # 상관관계
        if 'correlation' in additional and additional['correlation']:
            print(f"\n🔗 CORRELATION ANALYSIS")
            for key, value in additional['correlation'].items():
                if 'reason' in value:
                    print(f"  {value['reason']}")
        
        # 조정 요약
        if 'adjustment_summary' in additional:
            summary = additional['adjustment_summary']
            print(f"\n🎯 CONFIDENCE ADJUSTMENT")
            print(f"  Original: {summary['original_confidence']:.0f}% ({summary['original_action']})")
            print(f"  Adjustment: {summary['total_adjustment']:+.0f} points")
            print(f"  Final: {summary['adjusted_confidence']:.0f}% ({summary['adjusted_action']})")
            
            if summary['original_action'] != summary['adjusted_action']:
                print(f"\n  ⚠️  ACTION CHANGED: {summary['original_action']} → {summary['adjusted_action']}")
        
        print(f"\n{'='*70}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Enhanced Cryptocurrency Analysis with Macro, Temporal, and Correlation factors',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single coin with full analysis
  python3 run_full_analysis.py --ticker BTC --budget 5000000 --risk moderate
  
  # Portfolio analysis
  python3 run_full_analysis.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk aggressive
        """
    )
    
    parser.add_argument('--ticker', type=str, help='Single cryptocurrency ticker')
    parser.add_argument('--portfolio', nargs='+', help='Multiple tickers')
    parser.add_argument('--budget', type=float, required=True, help='Investment budget')
    parser.add_argument('--risk', choices=['conservative', 'moderate', 'aggressive'],
                       default='moderate', help='Risk profile')
    parser.add_argument('--exchange', default='binance', help='Exchange')
    parser.add_argument('--output', type=str, help='Save to JSON file')
    
    args = parser.parse_args()
    
    if not args.ticker and not args.portfolio:
        parser.error('Either --ticker or --portfolio required')
    
    try:
        analyzer = EnhancedCryptoAnalyzer(args.exchange)
        
        if args.portfolio:
            # 포트폴리오 분석
            results = {'portfolio': {}, 'total_budget': args.budget, 'risk_profile': args.risk}
            
            for ticker in args.portfolio:
                print(f"\n{'#'*70}")
                print(f"Analyzing {ticker.upper()}...")
                print(f"{'#'*70}")
                
                result = analyzer.analyze_enhanced(ticker, args.budget, args.risk)
                if 'error' not in result:
                    results['portfolio'][ticker] = result
                    print_enhanced_report(result)
            
            # 포트폴리오 요약
            print(f"\n{'='*70}")
            print(f"  PORTFOLIO SUMMARY")
            print(f"{'='*70}\n")
            print(f"  Total Budget: ${args.budget:,.2f}")
            print(f"  Risk Profile: {args.risk.capitalize()}\n")
            
            for ticker, result in results['portfolio'].items():
                signal = result['signal']
                print(f"  {ticker:4s}: {signal['action']:7s} "
                      f"(Confidence: {signal['confidence']:.0f}%, "
                      f"Risk: {signal['risk_level']})")
            
            print(f"\n{'='*70}\n")
            
        else:
            # 단일 코인 분석
            result = analyzer.analyze_enhanced(args.ticker, args.budget, args.risk)
            print_enhanced_report(result)
        
        # 파일 저장
        if args.output:
            import json
            output_data = results if args.portfolio else result
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, default=str, ensure_ascii=False)
            print(f"✅ Results saved to {args.output}")
    
    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
