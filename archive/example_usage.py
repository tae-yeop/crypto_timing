#!/usr/bin/env python3
"""
Example usage of crypto_analyzer.py

This script demonstrates various ways to use the cryptocurrency analyzer.
"""

import sys
from crypto_analyzer import CryptoAnalyzer, print_analysis_report

def example_single_coin():
    """Example: Analyze a single cryptocurrency."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Single Coin Analysis (BTC)")
    print("="*70)
    
    analyzer = CryptoAnalyzer(exchange='binance')
    
    # Analyze Bitcoin with 5 million budget and moderate risk
    result = analyzer.analyze(
        ticker='BTC',
        budget=5_000_000,
        risk_profile='moderate'
    )
    
    print_analysis_report(result)
    return result


def example_portfolio():
    """Example: Analyze multiple coins as a portfolio."""
    print("\n" + "="*70)
    print("EXAMPLE 2: Portfolio Analysis (BTC, ETH, SOL, XRP)")
    print("="*70)
    
    analyzer = CryptoAnalyzer(exchange='binance')
    
    # Analyze portfolio with 10 million budget
    tickers = ['BTC', 'ETH', 'SOL', 'XRP']
    results = analyzer.analyze_portfolio(
        tickers=tickers,
        budget=10_000_000,
        risk_profile='moderate'
    )
    
    # Print individual reports
    for ticker, analysis in results['portfolio'].items():
        print_analysis_report(analysis)
    
    # Portfolio summary
    print(f"\n{'='*70}")
    print(f"  PORTFOLIO SUMMARY")
    print(f"{'='*70}\n")
    print(f"  Total Budget:      ${results['total_budget']:,.2f}")
    print(f"  Risk Profile:      {results['risk_profile'].capitalize()}")
    print(f"\n  Allocations:")
    
    for ticker, analysis in results['portfolio'].items():
        if 'portfolio_allocation' in analysis:
            alloc = analysis['portfolio_allocation']
            pct = (alloc / results['total_budget']) * 100
            action = analysis['signal']['action']
            conf = analysis['signal']['confidence']
            print(f"    {ticker:4s}  ${alloc:>12,.2f} ({pct:>5.1f}%)  "
                  f"[{action:7s} - {conf:.0f}% confidence]")
    
    print(f"\n{'='*70}\n")
    
    return results


def example_different_risk_profiles():
    """Example: Compare different risk profiles for the same coin."""
    print("\n" + "="*70)
    print("EXAMPLE 3: Risk Profile Comparison (ETH)")
    print("="*70)
    
    analyzer = CryptoAnalyzer(exchange='binance')
    budget = 3_000_000
    
    risk_profiles = ['conservative', 'moderate', 'aggressive']
    results = {}
    
    for risk in risk_profiles:
        print(f"\n--- {risk.upper()} Profile ---\n")
        result = analyzer.analyze(
            ticker='ETH',
            budget=budget,
            risk_profile=risk
        )
        results[risk] = result
        
        # Print key metrics only
        signal = result['signal']
        position = result['position_plan']
        
        print(f"  Action:            {signal['action']}")
        print(f"  Confidence:        {signal['confidence']:.0f}%")
        print(f"  Total Allocation:  ${position['total_allocation']:,.2f}")
        print(f"  DCA Amount:        ${position['dca_plan']['total']:,.2f}")
        print(f"  Dip Amount:        ${position['dip_plan']['total']:,.2f}")
    
    return results


def example_custom_analysis():
    """Example: Access raw data for custom analysis."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Custom Data Analysis")
    print("="*70)
    
    from crypto_analyzer import DataFetcher, TechnicalAnalyzer
    
    fetcher = DataFetcher(exchange_id='binance')
    
    # Fetch data
    symbol = 'SOL/USDT'
    df = fetcher.fetch_ohlcv(symbol, timeframe='1d', limit=100)
    
    # Calculate indicators
    df = TechnicalAnalyzer.calculate_indicators(df)
    
    # Custom analysis: Find consecutive RSI oversold days
    print(f"\nAnalyzing {symbol}...")
    print(f"Total data points: {len(df)}")
    
    oversold_threshold = 30
    oversold_periods = df[df['rsi_14'] < oversold_threshold]
    
    print(f"\nOversold periods (RSI < {oversold_threshold}):")
    if not oversold_periods.empty:
        print(oversold_periods[['timestamp', 'close', 'rsi_14', 'volume']].tail(10))
    else:
        print("  No oversold periods in recent data")
    
    # Find potential bounce opportunities
    recent = df.tail(5)
    print(f"\nRecent 5 days:")
    print(recent[['timestamp', 'close', 'rsi_14', 'macd_histogram', 'bb_width']].to_string())
    
    # Check for squeeze (low Bollinger Band width)
    current_bb_width = df['bb_width'].iloc[-1]
    avg_bb_width = df['bb_width'].tail(50).mean()
    
    print(f"\nBollinger Band Squeeze Analysis:")
    print(f"  Current BB Width:  {current_bb_width:.4f}")
    print(f"  Average BB Width:  {avg_bb_width:.4f}")
    
    if current_bb_width < avg_bb_width * 0.7:
        print(f"  ⚠️  SQUEEZE DETECTED! Breakout likely soon.")
    else:
        print(f"  Normal volatility range.")


def main():
    """Run all examples."""
    print("\n" + "="*70)
    print("  Cryptocurrency Analyzer - Usage Examples")
    print("="*70)
    
    try:
        # Example 1: Single coin
        example_single_coin()
        
        # Example 2: Portfolio
        # example_portfolio()  # Uncomment to run
        
        # Example 3: Risk profiles
        # example_different_risk_profiles()  # Uncomment to run
        
        # Example 4: Custom analysis
        # example_custom_analysis()  # Uncomment to run
        
        print("\n✅ Examples completed successfully!")
        print("\nTo run the main analyzer from command line, use:")
        print("  python crypto_analyzer.py --ticker BTC --budget 5000000 --risk moderate")
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
