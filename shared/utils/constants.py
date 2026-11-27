LOG_DIR = r'/home/sidsa/projects/ai_investment_platform/logs'
CONSTITUENTS_SUPPORTED = ['NASDAQ100', 'SP500']

NASDAQ100 = 'NASDAQ100'
SP500 = 'SP500'

URL = {
    NASDAQ100: 'https://en.wikipedia.org/wiki/List_of_NASDAQ-100_companies',
    SP500: 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
}

SOURCE_UNIVERSE_COLUMNS = {
    NASDAQ100: ['Ticker', 'Company', 'ICB Industry[1]'],
    SP500: ['Symbol', 'Security', 'GICS Sector']
}

SOURCE_TO_TARGET_UNIVERSE_COL_MAP = {
    NASDAQ100: {
        'Ticker': 'ticker',
        'Company': 'name',
        'ICB Industry[1]': 'sector'
    },
    SP500: {
        'Symbol': 'ticker',
        'Security': 'name',
        'GICS Sector': 'sector'
    }
}

UNIVERSE_RESPONSE_SHAPE = {

}

ANALYSIS_START_DATE = '2016-01-01' # First signal date, first training fold
MAX_LOOKBACK_MONTHS = 24 # declared ceiling; any factor exceeding this trips the assert

# max_lookback: the longest window any factor needs

# Not the longest window your current factors need. The longest window the project has declared as its ceiling. That distinction is the whole answer
# to your buffer question, so let me be precise about it below. For P1's actual scope:
# Factor	                    Window	        Notes
# 12-1 momentum (P1-Build-2)	13 months	    12 months of returns plus the 1-month skip that avoids short-term reversal
# Volatility                    Undecided       Common choices span 1, 3, 6, 12, and 24 months. Selection made for the project is 24 months
# Liquidity / dollar volume     1–3 months      Short

# Momentum needs 13; a 24-month vol window would need 24. So MAX_LOOKBACK_MONTHS = 24 as a declared project ceiling.


BUFFER_MONTHS = 3 # mechanical: trading-day conversion, NaN holes, month alignment
PRICE_HIST_DATA_FETCH_END_DATE = '2026-08-01' # Need data till Jul 31. Yahoo finance end date is always -1
PRICE_HIST_DATA_FETCH_START_DATE = '2013-10-01' # ANALYSIS_START_DATE - MAX_LOOKBACK_MONTHS - BUFFER_MONTHS

# 24 months of burn in before analysis. This date is essentially (ANALYSIS_START_DATE - MAX_LOOKBACK_PERIOD - BUFFER_PERIOD) aka
# ('2016-01-01' - 13 months - ???)

# What burn-in actually is?

# A rolling indicator can't produce a value until its window is full. A 20-day moving average has no value on day 1 — you need 20 days of prices first.
# Same as a trader's screen after a data outage: the indicators are blank until enough bars have refilled.

# Similarly a factor's first computable date is not the first date you have prices for. It's the first date you have enough prior prices for.
# Burn-in is the gap.