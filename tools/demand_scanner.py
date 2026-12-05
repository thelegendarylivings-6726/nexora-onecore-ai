#!/usr/bin/env python3
"""Nexora V1: collect public global demand signals from Google News RSS.
No API key or paid service is required. Signals are not proof of willingness to pay.
"""
from __future__ import annotations
import concurrent.futures, datetime as dt, html, json, re, urllib.parse, urllib.request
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
NEED_TERMS = [
    '"looking for" OR "need a" OR "seeking" service',
    '"high demand" OR shortage OR underserved',
    '"small businesses" AND "struggling" service',
    '"business opportunity" OR "market gap"',
    '"hiring" OR "outsourcing" AND "service provider"',
]
HEADERS = {"User-Agent": "NexoraDemandScanner/1.0 (public RSS research)"}

def clean(value: str) -> str:
    return re.sub(r"\\s+", " ", html.unescape(value or "")).strip()

def fetch_query(job):
    market, term = job
    name, gl, hl, ceid = market
    params = urllib.parse.urlencode({"q": f"({term})", "hl": hl, "gl": gl, "ceid": ceid})
    request = urllib.request.Request("https://news.google.com/rss/search?" + params, headers=HEADERS)
    try:
        with urllib.request.urlopen(request, timeout=18) as response:
            root = ET.fromstring(response.read())
        rows = []
        for item in root.findall("./channel/item")[:5]:
            title, link = clean(item.findtext("title", "")), clean(item.findtext("link", ""))
            if title and link:
                rows.append({"market": name, "query": term, "title": title, "source": clean(item.findtext("source", "")),
                             "published_at": clean(item.findtext("pubDate", "")), "url": link})
        return rows
    except Exception as exc:
        return [{"market": name, "query": term, "error": str(exc)[:240]}]

def score(item):
    text = (item.get("title", "") + " " + item.get("query", "")).lower()
    positive = ("demand", "shortage", "looking for", "need", "seeking", "outsourcing", "hiring", "underserved", "market gap")
    negative = ("opinion", "sports", "celebrity", "weather")
    return max(0, 50 + 8 * sum(term in text for term in positive) - 15 * sum(term in text for term in negative))

def main():
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    jobs = [(market, term) for market in MARKETS for term in NEED_TERMS]
    collected = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(fetch_query, job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            collected.extend(future.result())
    seen, signals, errors = set(), [], []
    for row in collected:
        if row.get("error"):
            errors.append(row)
            continue
        key = row["url"].split("&")[0]
        if key in seen:
            continue
        seen.add(key)
        row["signal_score"] = score(row)
        row["validation_status"] = "unvalidated_public_signal"
        signals.append(row)
    signals.sort(key=lambda x: (x["signal_score"], x["published_at"]), reverse=True)
    top = signals[:50]
    Path("reports").mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "target_signals": 50, "signals_found": len(top), "queries_run": len(jobs),
        "markets": [m[0] for m in MARKETS], "cost_policy": "public RSS only; no paid API",
        "important_note": "Signals are leads, not verified customer demand or revenue forecasts.",
        "signals": top, "fetch_errors": errors,
    }
    Path(f"reports/demand-scan-{today}.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [f"# Nexora Global Demand Scan — {today}", "", f"- Queries run: {len(jobs)}",
             f"- Unique public signals found: {len(top)} (target: 50)",
             f"- Markets: {', '.join(m[0] for m in MARKETS)}", "- Cost: public RSS only; no paid API", "",
             "> Signals are unvalidated leads, not proof buyers will pay. Validate with real customers before building or spending.", ""]
    for i, row in enumerate(top, 1):
        lines += [f"## {i}. {row['title']}", f"- Market: {row['market']}",
                  f"- Source: {row.get('source') or 'Google News RSS'}", f"- Published: {row.get('published_at') or 'Not supplied'}",
                  f"- Signal score (heuristic, not probability): {row['signal_score']}", f"- Evidence: {row['url']}", ""]
    if errors:
        lines += ["## Fetch errors", f"- {len(errors)} query fetches returned errors.", ""]
    Path(f"reports/demand-scan-{today}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved {len(top)} signals from {len(jobs)} queries.")

if __name__ == "__main__":
    main()
