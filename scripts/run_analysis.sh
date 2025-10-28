#!/bin/bash
# 암호화폐 분석 실행 가이드
# ========================

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🚀 Cryptocurrency Analysis - Execution Guide"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 현재 위치 확인
if [ ! -f "crypto_analyzer.py" ]; then
    echo "❌ Error: Please run this script from /home/tyk/fin_agents/timing directory"
    exit 1
fi

# 함수: 명령 실행
run_command() {
    echo ""
    echo "🔹 $1"
    echo "   Command: $2"
    echo ""
    read -p "   Execute? (y/n): " choice
    if [ "$choice" = "y" ] || [ "$choice" = "Y" ]; then
        echo ""
        eval $2
        echo ""
        read -p "   Press Enter to continue..."
    fi
}

# 메뉴
while true; do
    clear
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  🎯 Choose Analysis Type"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "  0️⃣  Test Additional Modules (Fear & Greed, Halving, etc.)"
    echo ""
    echo "  📊 BASIC ANALYSIS (Technical Only)"
    echo "  1️⃣  Single Coin - BTC"
    echo "  2️⃣  Single Coin - ETH"
    echo "  3️⃣  Portfolio - BTC, ETH, SOL, XRP"
    echo ""
    echo "  🔥 ENHANCED ANALYSIS (Technical + Macro + Temporal + Correlation)"
    echo "  4️⃣  Enhanced Single - BTC"
    echo "  5️⃣  Enhanced Single - ETH"
    echo "  6️⃣  Enhanced Portfolio - BTC, ETH, SOL, XRP"
    echo ""
    echo "  💰 CUSTOM"
    echo "  7️⃣  Custom Ticker"
    echo "  8️⃣  Custom Portfolio"
    echo ""
    echo "  q️⃣  Quit"
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    read -p "Select (0-8, q): " option
    
    case $option in
        0)
            echo ""
            echo "🧪 Testing Additional Modules..."
            python3 test_modules.py
            echo ""
            read -p "Press Enter to continue..."
            ;;
        1)
            run_command "Basic Analysis: BTC (5M budget)" \
                "python3 crypto_analyzer.py --ticker BTC --budget 5000000 --risk moderate"
            ;;
        2)
            run_command "Basic Analysis: ETH (5M budget)" \
                "python3 crypto_analyzer.py --ticker ETH --budget 5000000 --risk moderate"
            ;;
        3)
            run_command "Basic Portfolio Analysis (10M budget)" \
                "python3 crypto_analyzer.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk moderate"
            ;;
        4)
            run_command "Enhanced Analysis: BTC (5M budget)" \
                "python3 run_full_analysis.py --ticker BTC --budget 5000000 --risk moderate"
            ;;
        5)
            run_command "Enhanced Analysis: ETH (5M budget)" \
                "python3 run_full_analysis.py --ticker ETH --budget 5000000 --risk moderate"
            ;;
        6)
            run_command "Enhanced Portfolio Analysis (10M budget)" \
                "python3 run_full_analysis.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk moderate"
            ;;
        7)
            echo ""
            read -p "Enter ticker (e.g., BTC, ETH, SOL): " ticker
            read -p "Enter budget: " budget
            read -p "Risk profile (conservative/moderate/aggressive) [moderate]: " risk
            risk=${risk:-moderate}
            
            echo ""
            echo "1. Basic Analysis"
            echo "2. Enhanced Analysis"
            read -p "Choose (1 or 2): " type
            
            if [ "$type" = "1" ]; then
                python3 crypto_analyzer.py --ticker $ticker --budget $budget --risk $risk
            else
                python3 run_full_analysis.py --ticker $ticker --budget $budget --risk $risk
            fi
            echo ""
            read -p "Press Enter to continue..."
            ;;
        8)
            echo ""
            read -p "Enter tickers (space-separated, e.g., BTC ETH SOL): " tickers
            read -p "Enter budget: " budget
            read -p "Risk profile [moderate]: " risk
            risk=${risk:-moderate}
            
            echo ""
            echo "1. Basic Portfolio"
            echo "2. Enhanced Portfolio"
            read -p "Choose (1 or 2): " type
            
            if [ "$type" = "1" ]; then
                python3 crypto_analyzer.py --portfolio $tickers --budget $budget --risk $risk
            else
                python3 run_full_analysis.py --portfolio $tickers --budget $budget --risk $risk
            fi
            echo ""
            read -p "Press Enter to continue..."
            ;;
        q|Q)
            echo ""
            echo "👋 Goodbye!"
            exit 0
            ;;
        *)
            echo ""
            echo "❌ Invalid option"
            sleep 1
            ;;
    esac
done
