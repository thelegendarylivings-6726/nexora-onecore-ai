#!/usr/bin/env python3
"""Build an honest portfolio dashboard from scanner outputs and owner-entered ledger."""
from __future__ import annotations
import argparse, html, json
from pathlib import Path
try:
    from .revenue_ledger import summary as ledger_summary
except ImportError:
    from revenue_ledger import summary as ledger_summary

def build(scan_path: str, plans_path: str, ledger_path: str, output: str) -> None:
    scan=json.loads(Path(scan_path).read_text(encoding="utf-8"))
    plans=json.loads(Path(plans_path).read_text(encoding="utf-8"))
    ledger=ledger_summary(ledger_path)
    signals=scan.get("signals", [])
    plan_rows=plans.get("plans", [])
    rows=[]
    for plan in plan_rows:
        evidence=plan.get("demand_evidence", {})
        rows.append("<tr><td>"+str(plan.get("priority_rank",""))+"</td><td>"+html.escape(plan.get("market",""))+"</td><td>"+html.escape(plan.get("category",""))+"</td><td>"+html.escape(evidence.get("headline",""))+"</td><td>"+html.escape(plan.get("status",""))+"</td><td><a href='"+html.escape(evidence.get("url") or "#",quote=True)+"'>Evidence</a></td></tr>")
    if not rows: rows=["<tr><td colspan='6'>No opportunity workplans yet.</td></tr>"]
    money=[]
    for currency, values in ledger.get("by_currency",{}).items():
        money.append("<tr><td>"+html.escape(currency)+"</td><td>"+str(values["verified_receipts"])+"</td><td>"+str(values["expenses"])+"</td><td>"+str(values["refunds"])+"</td><td>"+str(values["net_verified_cash"])+"</td><td>"+str(values["projections"])+"</td></tr>")
    if not money: money=["<tr><td colspan='6'>No ledger entries. No revenue is assumed.</td></tr>"]
    page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nexora Business Operations</title>
<style>body{font:16px system-ui;margin:2rem;background:#101820;color:#f4f6f8}main{max-width:1100px;margin:auto}section{background:#1b2935;padding:1rem;border-radius:12px;margin:1rem 0}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:.65rem;border-bottom:1px solid #465461;text-align:left}a{color:#82d7ff}.muted{color:#b9c5ce}.metrics{display:flex;gap:1rem;flex-wrap:wrap}.metric{background:#263746;padding:1rem;border-radius:10px;min-width:140px}</style>
<main><h1>Nexora Business Operations</h1><p class="muted">Generated research dashboard. Public signals are not confirmed buyers. Forecasts are not receipts.</p>
<div class="metrics"><div class="metric"><b>Public signals</b><h2>__SIGNALS__</h2></div><div class="metric"><b>Workplans</b><h2>__PLANS__</h2></div><div class="metric"><b>Verified receipts</b><h2>__RECEIPTS__</h2></div><div class="metric"><b>Net verified cash</b><h2>__NET__</h2></div></div>
<section><h2>Opportunity work queue</h2><table><thead><tr><th>Rank</th><th>Market</th><th>Category</th><th>Demand signal</th><th>Status</th><th>Source</th></tr></thead><tbody>__ROWS__</tbody></table></section>
<section><h2>Revenue and costs by currency</h2><table><thead><tr><th>Currency</th><th>Verified receipts</th><th>Expenses</th><th>Refunds</th><th>Net verified cash</th><th>Projections (separate)</th></tr></thead><tbody>__MONEY__</tbody></table></section>
<p class="muted">A business is not launch-ready until buyer validation, delivery capability, pricing, demo, quality checks, and required approvals are complete.</p></main></html>"""
    total_receipts=sum(v["verified_receipts"] for v in ledger.get("by_currency",{}).values())
    total_net=sum(v["net_verified_cash"] for v in ledger.get("by_currency",{}).values())
    page=page.replace("__SIGNALS__",str(len(signals))).replace("__PLANS__",str(len(plan_rows))).replace("__RECEIPTS__",str(round(total_receipts,2))).replace("__NET__",str(round(total_net,2))).replace("__ROWS__","".join(rows)).replace("__MONEY__","".join(money))
    target=Path(output); target.parent.mkdir(parents=True,exist_ok=True); target.write_text(page,encoding="utf-8")
    print(f"Dashboard written to {target}")

def main():
    p=argparse.ArgumentParser();p.add_argument("--scan",required=True);p.add_argument("--plans",required=True);p.add_argument("--ledger",default="data/revenue-ledger.jsonl");p.add_argument("--output",default="reports/dashboard.html");a=p.parse_args()
    build(a.scan,a.plans,a.ledger,a.output)
if __name__=="__main__":main()
