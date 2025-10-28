#!/bin/bash
# Quick Start Script for Crypto Analyzer
# This script installs dependencies and runs a test analysis

echo "=========================================="
echo "  Crypto Analyzer - Quick Start"
echo "=========================================="
echo ""

# Check Python version
echo "1. Checking Python version..."
python3 --version

# Install dependencies
echo ""
echo "2. Installing required packages..."
pip install -q ccxt pandas ta numpy requests

if [ $? -ne 0 ]; then
    echo "❌ Failed to install packages. Please run manually:"
    echo "   pip install ccxt pandas ta numpy requests"
    exit 1
fi

echo "✅ Packages installed successfully!"

# Test import
echo ""
echo "3. Testing imports..."
python3 -c "import ccxt, pandas, ta, numpy, requests; print('✅ All imports successful!')"

if [ $? -ne 0 ]; then
    echo "❌ Import test failed."
    exit 1
fi

# Show usage
echo ""
echo "=========================================="
echo "  Setup Complete!"
echo "=========================================="
echo ""
echo "You can now use the analyzer:"
echo ""
echo "  # Analyze single coin"
echo "  python3 crypto_analyzer.py --ticker BTC --budget 5000000 --risk moderate"
echo ""
echo "  # Analyze portfolio"
echo "  python3 crypto_analyzer.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk moderate"
echo ""
echo "  # Run examples"
echo "  python3 example_usage.py"
echo ""
echo "For more information, see README.md"
echo ""
