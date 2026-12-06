#!/usr/bin/env python3
"""Turn public demand signals into evidence-linked, one-hour launch workplans.

This module creates hypotheses and checklists only. It does not claim a business
has launched, set unsupported prices, contact prospects, spend money, or create
accounts. Human validation and approval remain mandatory.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

CATEGORIES = {
    "AI & automation": ("ai", "automation", "chatbot", "agent", "machine learning", "workflow"),
    "Software & web": ("software", "app", "website", "platform", "developer", "saas", "digital"),
    "Marketing & sales": ("marketing", "advertising", "sales", "lead generation", "seo", "social media"),
    "Operations & logistics": ("logistics", "delivery", "warehouse", "shipping", "operations", "supply chain"),
    "Professional services": ("accounting", "bookkeeping", "legal", "consulting", "recruit", "staffing"),
    "Commerce & local services": ("restaurant", "retail", "repair", "cleaning", "construction", "food"),
}

def classify(text: str) -> str:
    lowered = text.lower()
    scores = {name: sum(term in lowered for term in terms) for name, terms in CATEGORIES.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "Needs manual classification"

def make_plan(signal: dict, rank: int) -> dict:
    title = signal.get("title", "Untitled public signal")
    market = signal.get("market", "Unspecified market")
    category = classify(title + " " + signal.get("query", ""))
    return {
        "priority_rank": rank,
        "status": "hypothesis_needs_customer_validation",
        "opportunity_hypothesis": f"Investigate a paid {category.lower()} offer for the problem suggested by: {title}",
        "market": market,
        "category": category,
        "demand_evidence": {
            "headline": title,
            "source": signal.get("source") or "Google News RSS",
            "published_at": signal.get("published_at"),
            "url": signal.get("url"),
            "signal_score": signal.get("signal_score"),
            "validation_status": signal.get("validation_status", "unvalidated_public_signal"),
        },
        "delivery_capability": "not_yet_verified",
        "capability_gap_action": "Map required tasks to Nexora's existing tools and skills; if a gap remains, research a qualified provider. Do not promise delivery until verified.",
        "pricing": "research_required_no_price_assumed",
        "customer_validation": [
            "Find 5 relevant target businesses using public business sources.",
            "Confirm the exact problem with a decision-maker.",
            "Ask whether they currently pay to solve it and what alternatives they use.",
            "Request a paid pilot or clear buying commitment before treating demand as validated.",
        ],
        "one_hour_workplan_minutes": [
            {"minute_range": "00-10", "task": "Read the evidence and define one narrow customer problem."},
            {"minute_range": "10-20", "task": "Check 3 competitors, their offer, and publicly visible pricing; cite every finding."},
            {"minute_range": "20-30", "task": "Map delivery steps, tools, human effort, capability gaps, and provider dependencies."},
            {"minute_range": "30-40", "task": "Draft a single offer, scope, exclusions, and a price hypothesis grounded in competitor evidence."},
            {"minute_range": "40-50", "task": "Create a demo/landing-page draft and test the core customer journey."},
            {"minute_range": "50-60", "task": "Prepare 5 prospect records and outreach drafts; pause for owner approval before sending."},
        ],
        "owner_approval_required": [
            "Any paid tool, provider commitment, account creation, publication, or contract.",
            "Any prospect outreach or customer-facing promise.",
            "Any payment collection or legal/tax commitment.",
        ],
        "launch_gate": "Only mark launch-ready after demand, delivery capability, pricing, demo, and operational checks pass. A public signal alone is not enough.",
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("report", help="Path to demand-scan JSON")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    source = json.loads(Path(args.report).read_text(encoding="utf-8"))
    signals = source.get("signals", [])
    plans = [make_plan(signal, i + 1) for i, signal in enumerate(signals[:max(1, args.limit)])]
    output = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_report": str(args.report),
        "plans_created": len(plans),
        "important_note": "These are research workplans, not validated businesses, guaranteed launches, customers, or revenue.",
        "plans": plans,
    }
    Path("reports").mkdir(exist_ok=True)
    date = dt.datetime.now(dt.timezone.utc).date().isoformat()
    out = Path(f"reports/business-launch-workplans-{date}.json")
    out.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Created {len(plans)} evidence-linked workplans at {out}")

if __name__ == "__main__":
    main()
