# MarketLens AI
**Decision intelligence under uncertainty** — an offline prediction-market research and AI product portfolio prototype.

## Product
MarketLens compares probability models, represents model disagreement and evaluates decision rules on historical data. It is not a trading bot, investment recommendation or live forecasting service. No orders, accounts, API credentials or LLM calls are needed for the demo.

## Architecture
```mermaid
flowchart LR
 A[Private research project Phases 1–7.1] --> B[Allowlisted snapshot export]
 B --> C[Reviewed aggregate CSV + manifest]
 C --> D[Read-only Catalog]
 D --> E[Streamlit dashboard]
 D --> F[Phase 9 evidence tools]
```
The dashboard has Overview, Market Data, AI Models, Uncertainty Lab, Decision Lab, Backtesting, Statistical Validation and a planned Research Agent page. It reads actual exported reports; missing files cause a visible error, never a synthetic replacement. Snapshot hashes detect changes, not independent scientific validity. Daily curves are aggregated for presentation; reported maximum drawdown remains the original market-level statistic.

## Run the standalone demo
Python 3.12 recommended (check the cloud's supported versions).
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run marketlens_app.py
```
Deploy this standalone folder to a separate GitHub repository only after reviewing publication permissions. On Streamlit Community Cloud select the repository, branch and `marketlens_app.py` as main file. No secrets required. The source research repository is not required on the cloud.

## Research interpretation
Development results and the historical holdout are distinct. Model selection used validation data; Phase 7.1 intervals are post-hoc supplementary estimates on eligible subsets, not the full holdout. Missingness may bias results; no multiplicity correction. Independent BTC data are not used in the existing models. Model disagreement is not a justified ambiguity set. Prices are historical reference observations, costs hypothetical, and simulated payoffs are not executable returns or account ROI. No claims of profitability or universal superiority.

## Phase 9 contract
`marketlens.tools.list_tools()` and `read_research_table(catalog, table, filters, limit)` expose deterministic bounded evidence. Results include provenance and limitations. The LLM orchestration, evaluation and report generation are not implemented yet.
