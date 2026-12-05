# Nexora Autonomous Business Agent V1

## Objective
Find global business opportunities with a revenue-first filter and minimum operating cost. Initial target: up to 50 public demand signals per daily run.

## Architecture
1. Demand ingestion: public RSS across 10 countries and 5 demand themes.
2. Evidence store: timestamped JSON and Markdown reports in reports/.
3. Deduplication and ranking: URL deduplication and transparent heuristic score. Scores are prioritisation hints, not probabilities.
4. Validation queue (next module): verify problem evidence, competitor evidence, pricing evidence, and customer discovery.
5. Business model builder (next module): conservative revenue/cost assumptions, unit economics, break-even, risks, and citations.
6. Approval gate: no paid services, outreach, account creation, ads, contracts, or payments without explicit owner approval.
7. Revenue tracking: count verified receipts as revenue; keep projections separate.

## Daily run
GitHub Actions runs at 02:30 UTC (08:00 India Standard Time) and can be started manually. Reports are uploaded as workflow artifacts. The scanner uses Python standard library and Google News RSS; no paid API key is required.

## Guardrails
- A public article or search result is a lead, not proof of demand.
- Never invent customer counts, market size, competitor prices, or profit.
- Label estimates and assumptions clearly.
- Do not scrape private accounts or bypass access controls.
- Do not contact prospects, spend money, publish campaigns, or accept terms without owner approval.
- If fewer than 50 unique signals are available, report the actual count; never fabricate the remainder.

## Next build sequence
1. Improve signal quality and relevance checks.
2. Add competitor and pricing evidence collector.
3. Add opportunity scorecard: demand evidence, willingness-to-pay evidence, competition, delivery cost, regulation, time-to-first-sale.
4. Add business model and unit-economics generator.
5. Add owner review dashboard and approval queue.
6. Add customer lead research and approved outreach.
7. Add revenue reconciliation and daily alerts.
