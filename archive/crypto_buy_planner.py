"""
crypto_buy_planner.py
======================

This module implements a simple decision–support tool for planning
cryptocurrency purchases.  It encodes observations from research on
four major coins—Bitcoin (BTC), Ethereum (ETH), Solana (SOL) and
Ripple (XRP)—and uses them to determine whether current market
conditions are favourable for entry, and if so, how much to allocate
based on a user‑specified budget and risk appetite.  The script is
designed to run as a standalone program and is intended for
educational purposes; it does not fetch live market data or execute
trades.

Usage:
    python crypto_buy_planner.py

You will be prompted for:
    * total budget (in your base currency, e.g. KRW or USD)
    * risk profile (conservative, moderate, aggressive)

The program will then evaluate each coin based on predefined
technical indicators—price relative to support/resistance,
momentum (RSI), funding rate and open interest (OI)—and will
suggest whether to enter now, wait for a dip, or split orders.
Finally, it will break your budget into per‑coin allocations and
into DCA (dollar cost averaging) and dip orders according to the
selected risk profile.

Note: the figures used in this script are hardcoded based on
research as of 2025‑10‑08 and should be updated regularly for
real‑world use.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass
class CoinMetrics:
    """Container for storing current metrics of a cryptocurrency."""
    symbol: str
    price: float  # current price in USD
    support: Tuple[float, float]  # lower bound and upper bound of support zone
    resistance: Tuple[float, float]  # lower bound and upper bound of resistance zone
    rsi: float  # Relative Strength Index (0–100)
    funding: float  # perpetual funding rate as a decimal (e.g. 0.01 -> 1%)
    oi_billion: float  # aggregate open interest in billions of USD


class CoinEvaluator:
    """Evaluates whether it is a suitable time to buy a given coin."""

    # Thresholds for determining overbought/oversold conditions.
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30
    FUNDING_OVERHEATED = 0.02  # 2%: above this indicates a crowded long side
    OI_ELEVATED = 50  # billions USD: rough high threshold for BTC/ETH; lower for smaller coins

    def __init__(self, metrics: CoinMetrics):
        self.metrics = metrics

    def evaluate(self) -> str:
        """
        Determine whether now is a good entry point based on the coin's
        metrics.  Returns a short recommendation string.

        Criteria:
            • Price relative to support/resistance zones.
            • RSI relative to overbought/oversold thresholds.
            • Funding rate relative to an overheat threshold.
            • Open interest relative to a rough high threshold.

        Returns:
            A string summarising the recommendation: 'buy', 'caution'
            or 'wait'.
        """
        m = self.metrics
        # Price conditions
        near_support = m.support[0] * 0.98 <= m.price <= m.support[1] * 1.05
        above_resistance = m.price > m.resistance[1] * 1.02

        # Momentum condition
        rsi_overbought = m.rsi >= self.RSI_OVERBOUGHT
        rsi_oversold = m.rsi <= self.RSI_OVERSOLD

        # Funding condition
        funding_high = m.funding >= self.FUNDING_OVERHEATED

        # Open interest condition: apply per‑coin threshold if defined
        # Larger coins can absorb higher aggregate OI before signalling crowding.
        oi_thresholds = {
            "BTC": 90.0,  # billions USD; adjust threshold to flag elevated leverage near recent highs
            "ETH": 70.0,
            "SOL": 3.0,
            "XRP": 4.0,
        }
        threshold = oi_thresholds.get(m.symbol, self.OI_ELEVATED)
        high_oi = m.oi_billion >= threshold

        # Determine recommendation
        # High open interest can indicate leverage crowding; override buy condition
        if near_support and not funding_high and not high_oi and m.rsi < self.RSI_OVERBOUGHT:
            return "buy"  # Good entry near support with tame funding, moderate OI and RSI

        # If price is at or above resistance, or RSI overbought, or funding high, caution
        if above_resistance or rsi_overbought or funding_high or high_oi:
            return "wait"  # Overbought or overheated; better to wait for a dip

        # Default case: neutral – small DCA recommended
        return "caution"


def suggest_allocations(total_budget: float, risk_profile: str) -> Dict[str, Dict[str, float]]:
    """
    Compute per‑coin budget allocations and DCA/dip proportions based on risk profile.

    Args:
        total_budget: total amount the user wants to invest (in any currency).
        risk_profile: one of {'conservative', 'moderate', 'aggressive'}.

    Returns:
        A dictionary with coin symbols as keys and nested dicts with keys
        'allocation', 'dca', and 'dip' (each a float representing currency
        amount).  Allocation is the total amount assigned to that coin.
    """
    # Coin weighting by risk profile: values sum to 1
    if risk_profile == "conservative":
        weights = {"BTC": 0.60, "ETH": 0.30, "XRP": 0.05, "SOL": 0.05}
    elif risk_profile == "aggressive":
        weights = {"BTC": 0.35, "ETH": 0.35, "XRP": 0.15, "SOL": 0.15}
    else:  # default moderate
        weights = {"BTC": 0.45, "ETH": 0.35, "XRP": 0.10, "SOL": 0.10}

    # Proportion of allocation to DCA vs dip buying
    dca_ratio = 0.60
    dip_ratio = 0.40

    allocations: Dict[str, Dict[str, float]] = {}
    for symbol, weight in weights.items():
        alloc = total_budget * weight
        allocations[symbol] = {
            "allocation": alloc,
            "dca": alloc * dca_ratio,
            "dip": alloc * dip_ratio,
        }

    return allocations


def plan_dip_orders(dip_budget: float) -> Dict[str, float]:
    """
    Split a coin's dip budget into three tranches for successive support levels.

    Args:
        dip_budget: total budget reserved for dip purchases for a single coin.

    Returns:
        Dict with keys 'tier1', 'tier2', 'tier3' representing amounts for
        successive lower support levels.
    """
    # 50%, 35%, 15% split across three levels
    return {
        "tier1": dip_budget * 0.50,
        "tier2": dip_budget * 0.35,
        "tier3": dip_budget * 0.15,
    }


def main():
    """Main routine: gather user input, evaluate coins and output strategy."""
    print("\nCrypto Buy Planner (research‑based heuristic)\n")
    # Get budget
    while True:
        try:
            budget = float(input("Enter total budget (e.g. 5000000 for 5 million KRW): ").strip())
            if budget <= 0:
                raise ValueError
            break
        except ValueError:
            print("Please enter a positive number.")

    # Get risk profile
    risk_options = {"conservative", "moderate", "aggressive"}
    while True:
        risk_profile = input("Choose risk profile (conservative/moderate/aggressive) [moderate]: ").strip().lower()
        if not risk_profile:
            risk_profile = "moderate"
        if risk_profile in risk_options:
            break
        print("Invalid choice. Please select conservative, moderate or aggressive.")

    # Hardcoded metrics per coin as of 2025-10-08
    coin_data = {
        "BTC": CoinMetrics(
            symbol="BTC",
            price=124000.0,
            support=(115000.0, 120000.0),
            resistance=(125000.0, 127000.0),
            rsi=60.0,
            funding=0.0100,
            oi_billion=91.59,
        ),
        "ETH": CoinMetrics(
            symbol="ETH",
            price=4637.0,
            support=(4250.0, 4300.0),
            resistance=(4700.0, 4957.0),
            rsi=62.0,
            funding=0.0082,
            oi_billion=60.57,
        ),
        "SOL": CoinMetrics(
            symbol="SOL",
            price=235.0,
            support=(210.0, 220.0),
            resistance=(245.0, 250.0),
            rsi=55.0,
            funding=0.0030,  # neutral funding
            oi_billion=2.16,
        ),
        "XRP": CoinMetrics(
            symbol="XRP",
            price=2.99,
            support=(2.80, 2.90),
            resistance=(3.10, 3.20),
            rsi=62.0,
            funding=0.0099,
            oi_billion=3.0,
        ),
    }

    # Evaluate each coin
    evaluations: Dict[str, str] = {}
    for symbol, data in coin_data.items():
        evaluator = CoinEvaluator(data)
        evaluations[symbol] = evaluator.evaluate()

    # Compute allocations
    allocations = suggest_allocations(budget, risk_profile)

    # Print results
    print("\nEvaluation and Suggested Strategy (budget = {:.0f}, risk = {})".format(budget, risk_profile))
    print("=" * 70)
    for symbol in ["BTC", "ETH", "SOL", "XRP"]:
        status = evaluations[symbol]
        alloc = allocations[symbol]
        print(f"{symbol}: recommendation = {status}")
        print(
            f"  Total allocation: {alloc['allocation']:.0f}\n"
            f"    DCA (60%): {alloc['dca']:.0f}\n"
            f"    Dip  (40%): {alloc['dip']:.0f}\n"
        )
        dip_tiers = plan_dip_orders(alloc["dip"])
        print(
            f"    Dip tiers:\n"
            f"      Tier1 (near support): {dip_tiers['tier1']:.0f}\n"
            f"      Tier2 (mid support):  {dip_tiers['tier2']:.0f}\n"
            f"      Tier3 (deep dip):     {dip_tiers['tier3']:.0f}\n"
        )
    print("=" * 70)
    print("\nLegend: 'buy' indicates a favourable entry near support; 'wait' suggests the coin is overextended; 'caution' means neutral conditions and partial DCA may be appropriate.")


if __name__ == "__main__":
    main()