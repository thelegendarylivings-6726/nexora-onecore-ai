#!/usr/bin/env python3
"""Nexora V1: collect and filter public global B2B demand signals from Google News RSS.

No API key or paid service is required. Signals are unvalidated leads, not proof
of willingness to pay. The relevance filter intentionally prefers precision
over filling the 50-result target with unrelated headlines.
"""
from __future__ import annotations

import concurrent.futures
import datetime as dt
import html
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

MARKETS = [
    ("United States", "US", "en-US", "US:en"),
    ("United Kingdom", "GB", "en-GB", "GB:en"),
    ("Canada", "CA", "en-CA", "CA:en"),
    ("Australia", "AU", "en-AU", "AU:en"),
    ("United Arab Emirates", "AE", "en", "AE:en"),
    ("Saudi Arabia", "SA", "en", "SA:en"),
    ("Singapore", "SG", "en", "SG:en"),
    ("India", "IN", "en-IN", "IN:en"),
    ("Germany", "DE", "en", "DE:en"),
    ("Japan", "JP", "en", "JP:en"),
]

# Query for identifiable business problems rather than broad consumer/news topics.
NEED_TERMS = [
    '"restaurants" AND (chef OR cook OR kitchen) AND (shortage OR hiring OR vacancies)',
    '"hotels" AND (staffing OR housekeeping OR chef) AND (shortage OR hiring)',
    '"small businesses" AND (automation OR bookkeeping OR marketing) AND (need OR demand OR outsourcing)',
    '"businesses" AND ("customer support" OR "call answering") AND (outsourcing OR shortage)',
    '"ecommerce" AND (fulfilment OR logistics OR returns) AND (outsourcing OR demand)',
    '"SMEs" AND ("lead generation" OR marketing) AND (outsourcing OR hiring OR demand)',
    '"manufacturers" AND ("supply chain" OR logistics) AND (shortage OR provider OR outsourcing)',
    '"businesses" AND (cybersecurity OR compliance) AND (service provider OR shortage OR demand)',
]

DEMAND_TERMS = (
    "shortage", "struggling", "struggle", "difficulty", "difficult to hire",
    "hiring", "recruit", "looking for", "seeking", "need", "outsourcing",
    "outsourced", "demand", "vacancy", "vacancies", "job opening",
    "staffing", "staff",
)
BUSINESS_TERMS = (
    "restaurant", "hotel", "hospitality", "business", "company", "companies",
    "manufacturer", "manufacturing", "ecommerce", "retail", "retailer",
    "construction", "clinic", "dental", "property", "logistics", "supplier",
    "software", "cybersecurity", "accounting", "bookkeeping", "agency",
    "service", "cafe", "café", "chef", "cook",
)
EXCLUDE_TERMS = (
    "police", "court", "election", "president", "senate", "crime", "arrest",
    "murder", "football", "basketball", "celebrity", "movie", "concert",
    "weather", "fundraiser", "donation", "uncrustables",
)
HEADERS = {"User-Agent": "NexoraDemandScanner/1.1 (public RSS research)"}


def clean(value: str) -> str:
    return re.sub(r"\\s+", " ", html.unescape(value or "")).strip()


def is_relevant_signal(item: dict) -> bool:
    """Require a business/sector clue and a concrete need; reject obvious noise."""
    title = item.get("title", "").lower()
    if any(term in title for term in EXCLUDE_TERMS):
        return False
    has_need = any(term in title for term in DEMAND_TERMS)
    has_business = any(term in title for term in BUSINESS_TERMS)
    return has_need and has_business


def score(item: dict) -> int:
    """Transparent relevance score, not a probability or buyer-intent estimate."""
    title = item.get("title", "").lower()
    demand_hits = sum(term in title for term in DEMAND_TERMS)
    business_hits = sum(term in title for term in BUSINESS_TERMS)
    return max(0, min(100, 35 + 12 * demand_hits + 8 * business_hits))


def fetch_query(job):
    market, term = job
    name, gl, hl, ceid = market
    params = urllib.parse.urlencode({"q": f"({term})", "hl": hl, "gl": gl, "ceid": ceid})
    request = urllib.request.Request("https://news.google.com/rss/search?" + params, headers=HEADERS)
    try:
        with urllib.request.urlopen(request, timeout=18) as response:
            root = ET.fromstring(response.read())
        rows = []
        for item in root.findall("./channel/item")[:8]:
            title, link = clean(item.findtext("title", "")), clean(item.findtext("link", ""))
            if title and link:
                rows.append({
                    "market": name,
                    "query": term,
                    "title": title,
                    "source": clean(item.findtext("source", "")),
                    "published_at": clean(item.findtext("pubDate", "")),
                    "url": link,
                })
        return rows
    except Exception as exc:
        return [{"market": name, "query": term, "error": str(exc)[:240]}]


def main():
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    jobs = [(market, term) for market in MARKETS for term in NEED_TERMS]
    collected = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(fetch_query, job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            collected.extend(future.result())

    seen, signals, errors = set(), [], []
    rejected_count = 0
    for row in collected:
        if row.get("error"):
            errors.append(row)
            continue
        key = row["url"].split("&")[0]
        if key in seen:
            continue
        seen.add(key)
        if not is_relevant_signal(row):
            rejected_count += 1
            continue
        row["signal_score"] = score(row)
        row["validation_status"] = "unvalidated_public_signal"
        row["score_note"] = "Heuristic title relevance only; not probability or proof of buyer intent."
        signals.append(row)

    signals.sort(key=lambda x: (x["signal_score"], x["published_at"]), reverse=True)
    top = signals[:50]
    Path("reports").mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "target_signals": 50,
        "signals_found": len(top),
        "candidate_headlines_reviewed": len(seen),
        "irrelevant_headlines_filtered": rejected_count,
        "queries_run": len(jobs),
        "markets": [m[0] for m in MARKETS],
        "cost_policy": "public RSS only; no paid API",
        "important_note": "Signals are unvalidated leads, not verified customer demand or revenue forecasts. Fewer than 50 results is acceptable when relevance is low.",
        "signals": top,
        "fetch_errors": errors,
    }
    Path(f"reports/demand-scan-{today}.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    lines = [
        f"# Nexora Global Demand Scan — {today}", "",
        f"- Queries run: {len(jobs)}",
        f"- Candidate headlines reviewed: {len(seen)}",
        f"- Irrelevant headlines filtered: {rejected_count}",
        f"- Relevant public signals found: {len(top)} (target: up to 50)",
        f"- Markets: {', '.join(m[0] for m in MARKETS)}",
        "- Cost: public RSS only; no paid API", "",
        "> Signals are unvalidated leads, not proof buyers will pay. The scanner filters unrelated headlines and may return fewer than 50 rather than pad the report.", "",
    ]
    for i, row in enumerate(top, 1):
        lines += [
            f"## {i}. {row['title']}",
            f"- Market: {row['market']}",
            f"- Source: {row.get('source') or 'Google News RSS'}",
            f"- Published: {row.get('published_at') or 'Not supplied'}",
            f"- Signal score (heuristic, not probability): {row['signal_score']}",
            f"- Evidence: {row['url']}", "",
        ]
    if errors:
        lines += ["## Fetch errors", f"- {len(errors)} query fetches returned errors.", ""]
    Path(f"reports/demand-scan-{today}.md").write_text("\\n".join(lines), encoding="utf-8")
    print(
        f"Saved {len(top)} relevant signals from {len(jobs)} queries; "
        f"filtered {rejected_count} unrelated headlines."
    )


if __name__ == "__main__":
    main()
