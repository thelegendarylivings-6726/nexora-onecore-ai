#!/usr/bin/env python3
"""Append-only local ledger that separates verified receipts from projections."""
from __future__ import annotations
import argparse, datetime as dt, json
from pathlib import Path

def add_entry(path: str, entry: dict) -> dict:
    required = ("type", "amount", "currency", "description")
    missing = [key for key in required if key not in entry]
    if missing: raise ValueError("Missing fields: " + ", ".join(missing))
    amount=float(entry["amount"])
    if amount < 0: raise ValueError("Amount must be non-negative")
    if entry["type"] not in ("receipt", "expense", "refund", "projection"):
        raise ValueError("type must be receipt, expense, refund, or projection")
    if entry["type"] == "receipt" and entry.get("verified") is not True:
        raise ValueError("Receipts must be verified; use projection for unverified amounts")
    record={**entry, "amount": round(amount,2), "recorded_at_utc":dt.datetime.now(dt.timezone.utc).isoformat()}
    target=Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle: handle.write(json.dumps(record, ensure_ascii=False)+"\n")
    return record

def summary(path: str) -> dict:
    target=Path(path)
    rows=[json.loads(line) for line in target.read_text(encoding="utf-8").splitlines() if line.strip()] if target.exists() else []
    totals={}
    for row in rows:
        key=row["currency"]; totals.setdefault(key, {"verified_receipts":0.0,"expenses":0.0,"refunds":0.0,"projections":0.0})
        field={"receipt":"verified_receipts","expense":"expenses","refund":"refunds","projection":"projections"}[row["type"]]
        totals[key][field]+=row["amount"]
    for values in totals.values():
        values["net_verified_cash"] = round(values["verified_receipts"]-values["expenses"]-values["refunds"],2)
        for key in values: values[key]=round(values[key],2)
    return {"entries":len(rows),"by_currency":totals,"note":"Projections are excluded from verified receipts and net verified cash."}

def main():
    parser=argparse.ArgumentParser(); sub=parser.add_subparsers(dest="command",required=True)
    add=sub.add_parser("add"); add.add_argument("entry_json"); add.add_argument("--ledger",default="data/revenue-ledger.jsonl")
    report=sub.add_parser("summary"); report.add_argument("--ledger",default="data/revenue-ledger.jsonl")
    args=parser.parse_args()
    if args.command=="add": print(json.dumps(add_entry(args.ledger,json.loads(args.entry_json)),indent=2))
    else: print(json.dumps(summary(args.ledger),indent=2))
if __name__=="__main__": main()
