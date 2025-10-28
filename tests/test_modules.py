#!/usr/bin/env python3
"""
빠른 테스트: 추가 분석 모듈 동작 확인
"""

print("="*70)
print("Testing Enhanced Analysis Modules")
print("="*70)

# 1. Fear & Greed Index 테스트
print("\n1️⃣  Testing Fear & Greed Index...")
try:
    from enhanced_analyzer import MacroAnalyzer
    
    fg = MacroAnalyzer.get_fear_greed_index()
    if fg:
        print(f"   ✅ Value: {fg['value']} ({fg['classification']})")
        analysis = MacroAnalyzer.analyze_fear_greed(fg['value'])
        print(f"   📊 Signal: {analysis['signal']}")
        print(f"   💬 {analysis['reason']}")
    else:
        print("   ⚠️  Failed to fetch Fear & Greed data")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 2. BTC Dominance 테스트
print("\n2️⃣  Testing Bitcoin Dominance...")
try:
    btc_dom = MacroAnalyzer.get_bitcoin_dominance()
    if btc_dom:
        print(f"   ✅ BTC Dominance: {btc_dom:.2f}%")
        
        # BTC 관점
        btc_analysis = MacroAnalyzer.analyze_btc_dominance(btc_dom, 'BTC')
        print(f"   📊 BTC: {btc_analysis['reason']}")
        
        # ETH 관점
        eth_analysis = MacroAnalyzer.analyze_btc_dominance(btc_dom, 'ETH')
        print(f"   📊 ETH: {eth_analysis['reason']}")
    else:
        print("   ⚠️  Failed to fetch BTC Dominance")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 3. 반감기 사이클 테스트
print("\n3️⃣  Testing Halving Cycle...")
try:
    from temporal_analyzer import TemporalAnalyzer
    
    halving = TemporalAnalyzer.analyze_halving_cycle('BTC')
    print(f"   ✅ {halving['reason']}")
    print(f"   📊 Score adjustment: {halving['score_adjustment']:+d}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 4. 시간 패턴 테스트
print("\n4️⃣  Testing Temporal Patterns...")
try:
    from crypto_analyzer import DataFetcher
    from temporal_analyzer import TemporalAnalyzer
    
    fetcher = DataFetcher('binance')
    df = fetcher.fetch_ohlcv('BTC/USDT', '1d', 200)
    
    if not df.empty:
        # 요일 패턴
        day = TemporalAnalyzer.analyze_day_of_week_pattern(df)
        print(f"   ✅ Day Pattern: {day['reason']}")
        
        # 월별 계절성
        season = TemporalAnalyzer.analyze_month_seasonality(df)
        print(f"   ✅ Seasonality: {season['reason']}")
        
        # 변동성
        vol = TemporalAnalyzer.analyze_volatility_regime(df)
        print(f"   ✅ Volatility: {vol['reason']}")
    else:
        print("   ⚠️  Failed to fetch market data")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 5. 상관관계 테스트
print("\n5️⃣  Testing Correlation Analysis...")
try:
    from correlation_analyzer import CorrelationAnalyzer, MarketRegimeDetector
    
    # ETH vs BTC
    eth_df = fetcher.fetch_ohlcv('ETH/USDT', '1d', 200)
    btc_df = fetcher.fetch_ohlcv('BTC/USDT', '1d', 200)
    
    if not eth_df.empty and not btc_df.empty:
        # 상관계수
        corr = CorrelationAnalyzer.calculate_correlation(btc_df, eth_df, 30)
        print(f"   ✅ BTC-ETH Correlation: {corr:.2f}")
        
        # 상관 분석
        corr_analysis = CorrelationAnalyzer.analyze_btc_alt_correlation(btc_df, eth_df, 'ETH')
        print(f"   📊 {corr_analysis['reason']}")
        
        # 상대 강도
        rs = CorrelationAnalyzer.analyze_relative_strength(eth_df, btc_df, 'ETH')
        print(f"   📊 {rs['reason']}")
        
        # 시장 체제
        regime = MarketRegimeDetector.detect_regime(btc_df)
        regime_analysis = MarketRegimeDetector.analyze_regime(regime)
        print(f"   ✅ Market Regime: {regime}")
        print(f"   📊 {regime_analysis['reason']}")
    else:
        print("   ⚠️  Failed to fetch market data")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "="*70)
print("✅ Module Testing Complete!")
print("="*70)
print("\n💡 Next Steps:")
print("  1. Run basic analysis:")
print("     python3 crypto_analyzer.py --ticker BTC --budget 5000000")
print("\n  2. Run FULL enhanced analysis:")
print("     python3 run_full_analysis.py --ticker BTC --budget 5000000")
print("\n  3. Run portfolio analysis:")
print("     python3 run_full_analysis.py --portfolio BTC ETH SOL XRP --budget 10000000")
print()
