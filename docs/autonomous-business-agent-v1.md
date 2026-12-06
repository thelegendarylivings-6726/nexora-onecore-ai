# Nexora Autonomous Business Agent V1

## Objective
Find global business opportunities with a revenue-first filter and minimum operating cost. Initial target: up to 50 public demand signals per daily run. For the strongest signals, prepare evidence-linked one-hour business launch workplans.

## Current modules
1. **Demand scanner** (`tools/demand_scanner.py`): public Google News RSS searches across 10 countries and 5 demand themes (50 query combinations), URL deduplication, heuristic ranking, JSON and Markdown evidence reports.
2. **Business launch planner** (`tools/business_launch_planner.py`): converts the highest-ranked signals into up to 5 one-hour launch workplans. It classifies broad service categories, preserves source evidence, lists customer validation, competitor/pricing research, capability mapping, demo creation, testing, and approval gates.
3. **Capability registry** (`config/service_capabilities.json`): distinguishes available, buildable, partner-dependent, and approval-required services.
4. **Unit economics** (`tools/unit_economics.py`): calculates contribution and break-even from explicitly supplied assumptions; estimates are not actual results.
5. **Revenue ledger** (`tools/revenue_ledger.py`): separates verified receipts, expenses, refunds, and projections; unverified receipts are rejected.
6. **Tests** (`tests/`): covers planner gates, finance calculations, and projection-versus-revenue separation.

## One-hour workplan
- 00–10: define one narrow customer problem from the evidence.
- 10–20: research 3 competitors and source-backed pricing.
- 20–30: map delivery tasks, available tools, human effort, and capability gaps.
- 30–40: draft a scoped offer and evidence-based price hypothesis.
- 40–50: create a demo/landing-page draft and test the customer journey.
- 50–60: prepare 5 public-source prospects and outreach drafts; pause for owner approval before sending.

This is a target workflow, not a guarantee that a fully operational business can be launched in 60 minutes. External dependencies, verification, legal requirements, and customer validation may take longer.

## Daily run
GitHub Actions is configured for 02:30 UTC (08:00 India Standard Time) and manual dispatch. It runs tests, scans public RSS, creates up to 5 workplans, and uploads reports as artifacts. No paid API key is required.

## Next build sequence
1. Add source-backed competitor and pricing research.
2. Add a service capability registry so the planner can distinguish available, buildable, partner-dependent, and blocked services.
3. Add conservative unit economics, cost ceilings, and break-even calculations.
4. Add public business prospect research and a review queue.
5. Add owner dashboard, approval workflow, and verified revenue reconciliation.

## Guardrails
- Public articles are unvalidated leads, not proof of willingness to pay.
- Never invent customer counts, market size, competitor prices, or profit.
- Label estimates and assumptions clearly; do not fabricate missing signals.
- Do not scrape private accounts or bypass access controls.
- No paid services, provider commitments, account creation, ads, contracts, payments, or outreach without explicit owner approval.
- A plan is not a launched business. Only mark launch-ready after customer demand, delivery capability, pricing, demo, and operational checks pass.
- Count verified receipts as revenue; keep projections separate.
