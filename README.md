# AI Investment Platform

Building AI-native investment workflow products as portfolio for career transition into hands-on AI Product Manager roles in finance and AI-native firms.

## Status

Under active development. See CONTEXT.md for current state.

## Modules

1. **Factor Research Copilot** - AI-assisted equity factor research
2. **Backtesting Copilot** - Natural-language strategy simulation
3. **Portfolio Construction Copilot** - AI-assisted portfolio optimization
4. **ML Signal Lab** - AI-assisted ML experimentation for financial signals

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"   # pins in pyproject.toml
pip check
cp .env.example .env      # then add your API key
pytest                    # no test touches the network
```

### Data layer (Project 1, P1-Build-1)

```bash
python -m shared.data.mcp_server                                  # yfinance MCP server over stdio
python scripts/build_universe_snapshot.py --universe NASDAQ100    # one-time universe snapshot
```

The universe snapshot is a committed build-time artifact. After building one, commit the file under `shared/data/universes/` and pin its filename in `UNIVERSE_SNAPSHOTS` (`shared/data/universe.py`).

On WSL2, the Wikipedia scrape needs mirrored networking (`networkingMode=mirrored` in `C:\Users\<user>\.wslconfig`, then `wsl --shutdown`). This is a machine-local setting outside the repo.

## Tech Stack

- Python 3.11 (managed via pyenv)
- Anthropic API (Claude Sonnet)
- pandas, numpy, scipy
- yfinance → Polygon.io
- FastAPI + Streamlit
- WSL2 Ubuntu 26.04 dev environment
