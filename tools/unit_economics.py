#!/usr/bin/env python3
"""Conservative unit economics calculator. Estimates are never booked as revenue."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def calculate(data: dict) -> dict:
    price = float(data["selling_price"])
    variable = float(data.get("variable_cost_per_sale", 0))
    fixed = float(data.get("fixed_cost_per_period", 0))
    payment_pct = float(data.get("payment_fee_percent", 0))
    payment_fixed = float(data.get("payment_fee_fixed", 0))
    refund_pct = float(data.get("refund_rate_percent", 0))
    if min(price, variable, fixed, payment_pct, payment_fixed, refund_pct) < 0:
        raise ValueError("Inputs must be non-negative")
    if payment_pct > 100 or refund_pct > 100:
        raise ValueError("Percentages must be between 0 and 100")
    net_collected = price * (1 - refund_pct / 100)
    fees = price * payment_pct / 100 + payment_fixed
    contribution = net_collected - variable - fees
    break_even = None if contribution <= 0 else int(fixed // contribution) + (1 if fixed % contribution else 0)
    return {"currency": data.get("currency", "UNSPECIFIED"), "selling_price": price,
      "net_collected_after_expected_refunds": round(net_collected, 2),
      "payment_fees_estimate": round(fees, 2), "variable_cost": variable,
      "contribution_per_sale_estimate": round(contribution, 2),
      "fixed_cost_per_period": fixed, "break_even_sales_estimate": break_even,
      "status": "scenario_estimate_not_actual_financial_result",
      "assumptions": data.get("assumptions", [])}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("input", help="JSON file with scenario assumptions")
    parser.add_argument("--output", default="reports/unit-economics.json")
    args=parser.parse_args()
    result=calculate(json.loads(Path(args.input).read_text(encoding="utf-8")))
    out=Path(args.output); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
if __name__ == "__main__": main()
