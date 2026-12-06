# Nexora Autonomous Business Agent V1

## Business objective and daily targets
Build a global AI and automation solutions business, prioritizing verified paying customers and positive unit economics.
- Research target: up to 100 qualified public business-demand signals per day across 10 markets and 10 problem themes.
- Sales outcome goal: 1 new paying customer per day.
- These are operating targets, not guarantees. Do not fabricate or pad opportunities, customers, revenue, or profit. A customer counts only after a real payment is verified.

## Current modules
1. **Demand scanner** (`tools/demand_scanner.py`): 100 public Google News RSS query combinations across 10 countries, URL deduplication, relevance filtering, heuristic ranking, JSON and Markdown evidence reports. May return fewer than 100 qualified signals.
2. **Business launch planner** (`tools/business_launch_planner.py`): converts the top 10 signals into one-hour launch workplans. These are preparation plans, not launched companies or customers.
3. **Capability registry** (`config/service_capabilities.json`): distinguishes available, buildable, partner-dependent, and approval-required services.
4. **Unit economics** (`tools/unit_economics.py`): calculates contribution and break-even from explicitly supplied assumptions; estimates are not actual results.
5. **Revenue ledger** (`tools/revenue_ledger.py`): separates verified receipts, expenses, refunds, and projections; unverified receipts are rejected.
6. **Tests** (`tests/`): covers planner gates, finance calculations, and projection-versus-revenue separation.

## One-hour preparation workflow
- 00–10: define one narrow customer problem from the evidence.
- 10–20: research 3 competitors and source-backed pricing.
- 20–30: map delivery tasks, available tools, human effort, and capability gaps.
- 30–40: draft a scoped offer and evidence-based price hypothesis.
- 40–50: create a demo/landing-page draft and test the customer journey.
- 50–60: prepare public-source prospects and outreach drafts; pause for owner approval before sending unless an explicit authorization covers that exact workflow.

This is a target workflow, not a guarantee that a fully operational business can be launched in 60 minutes. External dependencies, verification, legal requirements, and customer validation may take longer.

## Daily run
GitHub Actions runs at 07:30 UTC (13:00 India Standard Time), on pushes to main, or by manual dispatch. It runs tests, scans public RSS, creates up to 10 workplans, and uploads reports as artifacts. No paid API key is required.

## Customer acquisition and revenue rules
- Rank opportunities by evidence quality, urgency, fit, ability to deliver, and plausible contribution margin.
- Validate actual buyer need and willingness to pay before counting demand as qualified sales intent.
- Follow up only within the user's explicit outreach authorization and applicable opt-out rules.
- A paying customer is counted only after a payment receipt is verified; a positive reply or verbal interest is not revenue.
- Track gross receipts, fees, refunds, operating costs, and net contribution separately.

## Guardrails
- Public articles are unvalidated leads, not proof of willingness to pay.
- Never invent customer counts, market size, competitor prices, or profit.
- Label estimates and assumptions clearly; do not fabricate missing signals.
- Do not scrape private accounts or bypass access controls.
- No paid services, provider commitments, account creation, ads, contracts, payments, or legal/tax commitments without explicit owner approval.
- A plan is not a launched business. Only mark launch-ready after customer demand, delivery capability, pricing, demo, and operational checks pass.
- Count verified receipts as revenue; keep projections separate.
