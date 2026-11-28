import asyncio

import modules.p1_factor_research.config as config
import shared.data.mcp_server as mcp
import shared.utils.constants as const


async def main():
    # Direct function calls (no MCP client) - a local smoke run. Requires a pinned snapshot.
    constituents = await mcp.get_universe_constituents(const.NASDAQ100)
    tickers = [constituent['ticker'] for constituent in constituents['constituents']]
    prices = await mcp.get_price_history(
        tickers,
        start=config.FETCH_START,
        end=config.FETCH_END_EXCLUSIVE,
    )
    return constituents, tickers, prices


if __name__ == '__main__':
    c, t, p = asyncio.run(main())
