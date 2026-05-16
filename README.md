# Trading Agent

LangGraph-based trading agent that orchestrates a full analysis pipeline from research ingestion to trade execution via MetaTrader 5.

## Architecture

```
start
  │
  ▼
Ingest research PDFs        ← cot_backend/ (COT data)
  │
  ▼
Macro Scorecard             ← Macro Scorecard/
  │
  ▼
Event Calendar Check        ← Event Calendar/        [upcoming events 72h]
  │
  ▼
Merge Context
  │
  ▼
Sentiment + Seasonality     ← sessonality/
  │
  ▼
Volatility Regime           ← DOR Assets/volatility_regime.py   [regime classifier]
  │
  ▼
Market Analysis (DOR)       ← DOR Assets/
  │
  ▼
Quant Analysis (conditional)← QuantSessionsAnalysis/
  │
  ▼
Trade Proposal
  │
  ▼
Risk Check                  ← Risk Calculator/       [pre-approval guard]
  │
  ▼
Human Approval
  │
  ▼
Execute via MT5 CLI         ← MT5CLI/
```

## Modules

| Folder | Role |
|---|---|
| `cot_backend/` | COT report ingestion (submodule → `gmmdev/cots_backend`) |
| `Macro Scorecard/` | Macro indicator scoring |
| `Event Calendar/` | High-impact economic event lookup (72h window) |
| `sessonality/` | Seasonal return patterns (FX, indices) |
| `DOR Assets/` | Daily Open Range analysis + volatility regime classifier |
| `QuantSessionsAnalysis/` | Session-based breakout strategy backtests |
| `Risk Calculator/` | Position sizing and pre-trade risk rules |
| `MT5CLI/` | MetaTrader 5 execution via CLI / REST bot |

## Setup

```bash
git clone --recurse-submodules git@github.com:GillMarMad/Trading-Agent.git
cd Trading-Agent
pip install langgraph langchain-anthropic
```

Each module has its own `requirements.txt`. See individual folders for usage docs.
