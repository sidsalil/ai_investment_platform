LOG_DIR = r'/home/sidsa/projects/ai_investment_platform/logs'

NASDAQ100 = 'NASDAQ100'
SP500 = 'SP500'
CONSTITUENTS_SUPPORTED = [NASDAQ100, SP500]

URL = {
    NASDAQ100: 'https://en.wikipedia.org/wiki/List_of_NASDAQ-100_companies',
    SP500: 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
}

# Research-window constants (ANALYSIS_START, FETCH_START, DATA_END, MAX_LOOKBACK_MONTHS,
# BUFFER_MONTHS) moved to modules/p1_factor_research/config.py - decision #44.
