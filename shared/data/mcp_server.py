import pandas as pd
import requests
import yfinance as yf
import asyncio
import io
# import json
import shared.utils.my_logger as my_logger
import shared.utils.constants as const
from typing import Literal, Any
from fastmcp.exceptions import ToolError
from datetime import datetime
# from pprint import pprint

logger = my_logger.setup_logger(__name__)

async def get_price_history(tickers: list[str], start_date: str, end_date: str) -> dict[str, pd.DataFrame]:
    # all = yf.Tickers(['MSFT', 'GOOG']).download(
    #     start=start_date,
    #     end=end_date,
    #     auto_adjust=False,
    #     group_by='ticker'
    # )
    df = await asyncio.to_thread(
        yf.download,
        tickers=tickers,
        start=start_date,
        end=end_date,
        auto_adjust=False,
        group_by='ticker',
        multi_level_index=False
    )
    df = df.T
    all_tickers = df.index.get_level_values(0).unique()
    all_price_types = df.index.get_level_values(1).unique()
    temp = {
        price_type.lower(): {
            ticker: df.loc[ticker, price_type].round(2).to_list()
            for ticker in all_tickers
        }
        for price_type in all_price_types
    }
    response = {}
    response['dates'] = df.columns.to_list()
    response['open'] = temp['open']
    response['high'] = temp['high']
    response['low'] = temp['low']
    response['raw_close'] = temp['close']
    response['adj_close'] = temp['adj close']
    response['volume'] = temp['volume']
    response['coverage'] = {}
    response['meta'] = {
        'source': 'yfinance.download()',
        "interval": "1d",
        "data_fetch_start_date": start_date,
        "data_fetch_end_date": end_date,
        "data_fetch_timestamp": datetime.now()
    }

    return response

async def get_universe_constituents(universe: Literal['NASDAQ100', 'SP500'], as_of_date: str) -> dict[str, Any]:
    
    if not universe or universe.upper() not in const.CONSTITUENTS_SUPPORTED:
        raise ToolError(f'universe should be one of the accepted values: [{const.NASDAQ100}, {const.SP500}]')
        
    logger.info(f'Universe selected: {universe}')
    
    # Define the targeted Wikipedia URL
    url = const.URL[universe]
    
    # Define a User-Agent header to avoid a 403 Forbidden error from Wikipedia
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    }

    logger.info(f'Getting consituents from: {url}')

    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    tables = pd.read_html(io.StringIO(response.text))
    
    # Route to specific helper function based on universe selection
    if universe.upper() == const.NASDAQ100:
        universe_constituents = _extract_nasdaq100_tickers(tables)
    elif universe.upper() == const.SP500:
        universe_constituents = _extract_sp500_tickers(tables)
    else:
        universe_constituents = None
    # print(json.dumps(universe_constituents))
    logger.info(f"Total constituent tickers: {len(universe_constituents['constituents']) if universe_constituents is not None else 0}")
    return universe_constituents


def _extract_nasdaq100_tickers(tables: list) -> dict[str, Any]:
    """Extracts ticker symbols for the NASDAQ100 universe."""
    # The first table on the page contains the current component stocks
    df = next(df for df in tables if "Ticker" in df.columns)
    df.rename(columns=const.SOURCE_TO_TARGET_UNIVERSE_COL_MAP[const.NASDAQ100], inplace=True)

    constituents = df.to_dict(orient="records")
    for constituent in constituents:
        constituent['ticker'] = constituent['ticker'].replace('.B', '-B')
    
    response = {}
    response['universe'] = const.NASDAQ100.lower()
    response['as_of'] = ''
    response['constituents'] = constituents
    response['meta'] = {}
    response['meta']['source_url'] = const.URL[const.NASDAQ100]
    response['meta']['snapshot_file'] = ''
    response['meta']['symbol_convention'] = 'canonical'
    response['meta']['sector_taxonomy'] = 'sector is same as ICB Industry from Wiki URL'
    # json_resp = json.dumps(response, ensure_ascii=False)
    return response


def _extract_sp500_tickers(tables: list) -> dict[str, Any]:
    """Extracts constituents for the SP500 universe."""
    df = tables[0][const.SOURCE_UNIVERSE_COLUMNS[const.SP500]].copy()
    df.rename(columns=const.SOURCE_TO_TARGET_UNIVERSE_COL_MAP[const.SP500], inplace=True)

    constituents = df.to_dict(orient="records")
    for constituent in constituents:
        constituent['ticker'] = constituent['ticker'].replace('.B', '-B')
    response = {}
    response['universe'] = const.SP500.lower()
    response['as_of'] = ''
    response['constituents'] = constituents
    response['meta'] = {}
    response['meta']['source_url'] = const.URL[const.SP500]
    response['meta']['snapshot_file'] = ''
    response['meta']['symbol_convention'] = 'canonical'
    response['meta']['sector_taxonomy'] = 'sector is same as GICS Sector from Wiki URL'
    # json_resp = json.dumps(response, ensure_ascii=False)
    return response

async def get_sector_classification(tickers: list[str]) -> dict[str, str]:
    ...


if __name__ == '__main__':
    # asyncio.run(get_price_history([], '2026-01-01', '2026-05-31'))
    asyncio.run(get_universe_constituents(const.NASDAQ100, '2026-08-03'))
