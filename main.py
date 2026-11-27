import shared.data.mcp_server as mcp
import shared.utils.constants as const
import asyncio

async def main():
    # mcp.get_universe_constituents(const.SP500, '2026-08-03')
    constituents = await mcp.get_universe_constituents(const.NASDAQ100, '2026-08-03')
    tickers = [constituent['ticker'] for constituent in constituents['constituents']]
    prices = await mcp.get_price_history(
        tickers,
        start_date=const.PRICE_HIST_DATA_FETCH_START_DATE,
        # start_date='2026-01-01',
        end_date=const.PRICE_HIST_DATA_FETCH_END_DATE
    ) # YYYY-MM-DD
    return constituents, tickers, prices

if __name__ == '__main__':
    # asyncio.run(get_price_history([], '2026-01-01', '2026-05-31'))
    # asyncio.run(mcp.get_universe_constituents(const.SP500, '2026-08-03'))
    # asyncio.run(mcp.get_universe_constituents(const.NASDAQ100, '2026-08-03'))
    c, t, p = asyncio.run(main())