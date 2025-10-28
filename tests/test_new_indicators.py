#!/usr/bin/env python3
"""
test_new_indicators.py
=====================

새로 추가된 4가지 지표들이 제대로 작동하는지 테스트하는 스크립트
"""

import sys
import traceback

def test_imports():
    """필요한 패키지들이 모두 import되는지 확인"""
    print("="*70)
    print("1. Testing Imports...")
    print("="*70)
    
    try:
        import ccxt
        print("✓ ccxt imported successfully")
    except ImportError as e:
        print(f"✗ ccxt import failed: {e}")
        return False
    
    try:
        import pandas as pd
        print("✓ pandas imported successfully")
    except ImportError as e:
        print(f"✗ pandas import failed: {e}")
        return False
    
    try:
        import numpy as np
        print("✓ numpy imported successfully")
    except ImportError as e:
        print(f"✗ numpy import failed: {e}")
        return False
    
    try:
        import ta
        print("✓ ta imported successfully")
    except ImportError as e:
        print(f"✗ ta import failed: {e}")
        return False
    
    try:
        from scipy.signal import find_peaks
        print("✓ scipy.signal imported successfully")
    except ImportError as e:
        print(f"✗ scipy.signal import failed: {e}")
        print("  → Run: pip install scipy>=1.11.0")
        return False
    
    try:
        import requests
        print("✓ requests imported successfully")
    except ImportError as e:
        print(f"✗ requests import failed: {e}")
        return False
    
    print("\n✅ All imports successful!\n")
    return True


def test_analyzer_import():
    """crypto_analyzer.py가 정상적으로 import되는지 확인"""
    print("="*70)
    print("2. Testing Analyzer Import...")
    print("="*70)
    
    try:
        from crypto_analyzer import (
            CryptoAnalyzer,
            DataFetcher,
            TechnicalAnalyzer,
            SignalGenerator,
            MarketData
        )
        print("✓ CryptoAnalyzer imported successfully")
        print("✓ DataFetcher imported successfully")
        print("✓ TechnicalAnalyzer imported successfully")
        print("✓ SignalGenerator imported successfully")
        print("✓ MarketData imported successfully")
        
        print("\n✅ Analyzer import successful!\n")
        return True
    except Exception as e:
        print(f"\n✗ Analyzer import failed:")
        print(f"  {e}")
        traceback.print_exc()
        return False


def test_new_methods():
    """새로 추가된 메서드들이 존재하는지 확인"""
    print("="*70)
    print("3. Testing New Methods...")
    print("="*70)
    
    try:
        from crypto_analyzer import DataFetcher, TechnicalAnalyzer
        
        # DataFetcher 새 메서드
        fetcher = DataFetcher('binance')
        
        if hasattr(fetcher, 'fetch_long_short_ratio'):
            print("✓ DataFetcher.fetch_long_short_ratio() exists")
        else:
            print("✗ DataFetcher.fetch_long_short_ratio() NOT FOUND")
            return False
        
        # TechnicalAnalyzer 새 메서드들
        if hasattr(TechnicalAnalyzer, 'calculate_avwap'):
            print("✓ TechnicalAnalyzer.calculate_avwap() exists")
        else:
            print("✗ TechnicalAnalyzer.calculate_avwap() NOT FOUND")
            return False
        
        if hasattr(TechnicalAnalyzer, 'detect_rsi_divergence'):
            print("✓ TechnicalAnalyzer.detect_rsi_divergence() exists")
        else:
            print("✗ TechnicalAnalyzer.detect_rsi_divergence() NOT FOUND")
            return False
        
        if hasattr(TechnicalAnalyzer, 'analyze_oi_trend'):
            print("✓ TechnicalAnalyzer.analyze_oi_trend() exists")
        else:
            print("✗ TechnicalAnalyzer.analyze_oi_trend() NOT FOUND")
            return False
        
        print("\n✅ All new methods found!\n")
        return True
        
    except Exception as e:
        print(f"\n✗ Method test failed:")
        print(f"  {e}")
        traceback.print_exc()
        return False


def test_market_data_fields():
    """MarketData에 새 필드들이 추가되었는지 확인"""
    print("="*70)
    print("4. Testing MarketData Fields...")
    print("="*70)
    
    try:
        from crypto_analyzer import MarketData
        from datetime import datetime
        
        # 테스트용 MarketData 생성
        data = MarketData(
            symbol='BTC/USDT',
            timestamp=datetime.now(),
            price=65000.0,
            volume_24h=1000000.0,
            price_change_24h=2.5,
            high_24h=66000.0,
            low_24h=64000.0
        )
        
        # 새 필드들 체크
        new_fields = [
            'avwap',
            'avwap_distance',
            'rsi_divergence',
            'oi_trend',
            'long_short_ratio',
            'open_interest_change'
        ]
        
        all_found = True
        for field in new_fields:
            if hasattr(data, field):
                print(f"✓ MarketData.{field} exists")
            else:
                print(f"✗ MarketData.{field} NOT FOUND")
                all_found = False
        
        if all_found:
            print("\n✅ All new fields found!\n")
            return True
        else:
            return False
        
    except Exception as e:
        print(f"\n✗ Field test failed:")
        print(f"  {e}")
        traceback.print_exc()
        return False


def run_live_test():
    """실제 BTC 데이터로 간단히 분석 실행"""
    print("="*70)
    print("5. Running Live Test with BTC...")
    print("="*70)
    
    try:
        from crypto_analyzer import CryptoAnalyzer
        
        analyzer = CryptoAnalyzer('binance')
        print("✓ Analyzer initialized")
        
        print("\n⏳ Fetching BTC data and running analysis...")
        print("   (This may take 10-20 seconds...)\n")
        
        result = analyzer.analyze('BTC', budget=5000000, risk_profile='moderate')
        
        if 'error' in result:
            print(f"✗ Analysis failed: {result['error']}")
            return False
        
        print("\n" + "="*70)
        print("📊 ANALYSIS RESULTS")
        print("="*70)
        
        # 기본 정보
        print(f"\n💰 Ticker: {result['ticker']}")
        print(f"💵 Price: ${result['market_data']['price']:,.2f}")
        print(f"📈 24h Change: {result['market_data']['price_change_24h']:+.2f}%")
        
        # 새 지표들
        print("\n" + "-"*70)
        print("🆕 NEW INDICATORS")
        print("-"*70)
        
        md = result['market_data']
        
        if md.get('avwap'):
            print(f"✓ AVWAP: ${md['avwap']:,.2f}")
            if md.get('avwap_distance'):
                print(f"  Distance: {md['avwap_distance']:+.2f}%")
        else:
            print("⚠ AVWAP: Not calculated")
        
        if md.get('rsi_divergence'):
            print(f"✓ RSI Divergence: {md['rsi_divergence']}")
        else:
            print("✓ RSI Divergence: None detected")
        
        if md.get('long_short_ratio'):
            print(f"✓ Long/Short Ratio: {md['long_short_ratio']:.2f}")
        else:
            print("⚠ Long/Short Ratio: Not available")
        
        if md.get('oi_trend'):
            print(f"✓ OI Trend: {md['oi_trend']}")
        else:
            print("⚠ OI Trend: Not calculated")
        
        # 시그널
        print("\n" + "-"*70)
        print("🎯 TRADING SIGNAL")
        print("-"*70)
        
        signal = result['signal']
        print(f"Action: {signal['action']}")
        print(f"Confidence: {signal['confidence']:.1f}%")
        print(f"Risk Level: {signal['risk_level']}")
        print(f"Position Size: {signal['position_size_pct']*100:.1f}%")
        
        print("\n" + "="*70)
        print("✅ LIVE TEST COMPLETED SUCCESSFULLY!")
        print("="*70 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Live test failed:")
        print(f"  {e}")
        traceback.print_exc()
        return False


def main():
    """메인 테스트 실행"""
    print("\n" + "="*70)
    print("🧪 NEW INDICATORS TEST SUITE")
    print("="*70 + "\n")
    
    tests = [
        ("Package Imports", test_imports),
        ("Analyzer Import", test_analyzer_import),
        ("New Methods", test_new_methods),
        ("MarketData Fields", test_market_data_fields),
        ("Live Test", run_live_test)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"\n✗ {test_name} crashed: {e}")
            traceback.print_exc()
            results.append((test_name, False))
        
        print()  # 줄바꿈
    
    # 최종 결과
    print("="*70)
    print("📋 FINAL RESULTS")
    print("="*70)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} | {test_name}")
    
    passed = sum(1 for _, s in results if s)
    total = len(results)
    
    print("\n" + "="*70)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ ALL TESTS PASSED! 🎉")
        print("="*70 + "\n")
        return 0
    else:
        print(f"⚠ {total - passed} test(s) failed")
        print("="*70 + "\n")
        return 1


if __name__ == '__main__':
    sys.exit(main())
