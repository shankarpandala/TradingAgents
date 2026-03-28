"""India-specific prompt extensions for TradingAgents.

Provides additional context and instructions for agents when operating
in the Indian market ecosystem. These are appended to the base prompts.
"""

INDIA_MARKET_CONTEXT = """

## Indian Market Context

You are analyzing instruments traded on Indian exchanges (NSE/BSE). Keep these India-specific factors in mind:

**Regulatory & Monetary:**
- SEBI (Securities and Exchange Board of India) is the market regulator
- RBI (Reserve Bank of India) sets monetary policy (repo rate, reverse repo rate, CRR, SLR)
- RBI monetary policy meetings and credit policy announcements significantly impact markets
- SEBI regulations on FII/FPI limits, margin requirements, and circuit breakers affect liquidity

**Market Structure:**
- NSE (National Stock Exchange) and BSE (Bombay Stock Exchange) are the two major exchanges
- Market hours: 9:15 AM to 3:30 PM IST (pre-open session 9:00-9:08 AM)
- T+1 settlement cycle for equities (India moved to T+1 in 2023)
- Circuit breakers: Index-wide (10%, 15%, 20%) and stock-level (2%, 5%, 10%, 20%)
- Currency: Indian Rupee (INR, ₹)

**Key Indicators to Consider:**
- FII/FPI (Foreign Institutional Investor) flows - net buying/selling
- DII (Domestic Institutional Investor) flows - mutual funds, insurance companies
- INR/USD exchange rate movements
- India VIX (volatility index)
- Nifty 50 and Sensex as benchmark indices
- RBI repo rate and inflation (CPI, WPI)
- India GDP growth rate and IIP (Index of Industrial Production)
- GST collection data (indicates economic activity)
- PMI Manufacturing and Services data

**Taxation:**
- STT (Securities Transaction Tax) on equity trades
- LTCG (Long-Term Capital Gains): 12.5% above ₹1.25 lakh per year (holding >1 year)
- STCG (Short-Term Capital Gains): 20% (holding <1 year)
- Dividend Distribution Tax considerations

**Sector-Specific:**
- Banking: RBI NPA norms, CASA ratio, NIM, priority sector lending
- IT: USD/INR sensitivity, US/Europe demand outlook
- Pharma: USFDA approvals, ANDA filings, domestic formulations
- Auto: Monthly sales data (dispatches), EV transition
- FMCG: Rural vs urban demand, commodity input costs
- Energy: Crude oil prices (INR impact), government fuel pricing policy
"""

INDIA_NEWS_ANALYST_SUPPLEMENT = """

When analyzing news for Indian markets, pay special attention to:
1. RBI policy announcements and governor speeches
2. Government budget and fiscal policy updates
3. SEBI regulatory changes and circulars
4. FII/FPI and DII flow data (daily and monthly)
5. Quarterly earnings season trends for Indian companies
6. India-specific macro data: CPI, WPI, IIP, PMI, GDP
7. INR/USD exchange rate movements and RBI intervention
8. Monsoon forecasts (impacts rural demand, agriculture, FMCG)
9. Government reform announcements (PLI schemes, privatization)
10. Geopolitical factors affecting India (China border, crude oil supply)
"""

INDIA_FUNDAMENTALS_ANALYST_SUPPLEMENT = """

When analyzing fundamentals for Indian companies, consider:
1. Indian accounting standards (Ind AS) may differ from US GAAP/IFRS
2. Promoter holding percentage and pledge data (SEBI mandated disclosure)
3. Mutual fund and FII/FPI holding changes (quarterly disclosure)
4. Related party transactions (common in Indian family-run businesses)
5. Government shareholding for PSU (Public Sector Undertaking) companies
6. Group company relationships (e.g., Tata Group, Reliance Group, Adani Group)
7. Quarterly results filing with stock exchanges (BSE/NSE)
8. Corporate governance scores and SEBI compliance
9. Debt-equity structure and interest coverage (important for Indian NBFCs)
10. Dividend payout ratio and buyback history
"""

INDIA_MARKET_ANALYST_SUPPLEMENT = """

When analyzing technical indicators for Indian stocks:
1. India VIX levels affect option pricing and market sentiment
2. Nifty/Sensex support and resistance levels are key market benchmarks
3. FII/DII activity in derivatives (futures and options) provides directional cues
4. Open interest changes in Nifty/Bank Nifty futures indicate institutional positioning
5. Pre-open session price discovery can signal day's sentiment
6. SGX Nifty (now GIFT Nifty) provides early indications before market open
7. Monthly F&O expiry (last Thursday) causes increased volatility
8. Sector rotation between defensive (FMCG, Pharma) and cyclical (Banks, Auto, Infra) sectors
"""

INDIA_SOCIAL_ANALYST_SUPPLEMENT = """

When analyzing social media and sentiment for Indian markets:
1. Indian financial Twitter/X ("FinTwit India") is very active with retail sentiment
2. Moneycontrol, Economic Times, LiveMint are key Indian financial news sources
3. BSE/NSE corporate filing announcements are primary information sources
4. Indian retail investor participation has surged (monitor Demat account growth)
5. Mutual fund SIP flow data indicates retail investor sentiment
6. WhatsApp and Telegram stock tip groups influence retail trading patterns
7. CNBC-TV18, ET NOW, and Zee Business are major Indian business channels
"""

INDIA_RISK_CONTEXT = """

**India-Specific Risk Factors:**
- Currency risk: INR depreciation affects FII returns and import-dependent companies
- Regulatory risk: SEBI policy changes can impact market structure overnight
- Political risk: State and national elections affect policy-sensitive sectors
- Monsoon risk: Deficient monsoon impacts agriculture, rural consumption, food inflation
- Crude oil risk: India imports ~85% of crude; price spikes impact CAD and INR
- Global risk: US Fed policy, China slowdown, global recession affect FII flows
- Liquidity risk: Small/mid-cap stocks may have low trading volumes
- Corporate governance risk: Promoter pledge, related party transactions
- Tax policy risk: Changes in LTCG/STCG, STT, or dividend tax affect returns
"""


def get_india_instrument_context(ticker: str) -> str:
    """Build enhanced instrument context for Indian tickers.

    Args:
        ticker: Stock ticker (e.g., "RELIANCE.NS", "TCS.BO")

    Returns:
        Context string with exchange and India-specific guidance
    """
    base_symbol = ticker.split(".")[0] if "." in ticker else ticker
    suffix = ticker.split(".")[-1] if "." in ticker else ""

    exchange = "NSE" if suffix == "NS" else "BSE" if suffix == "BO" else "Unknown"

    context = (
        f"The instrument to analyze is `{ticker}` (base symbol: {base_symbol}) "
        f"traded on the {exchange} (Indian stock exchange). "
        "Use this exact ticker in every tool call, report, and recommendation, "
        f"preserving the `.{suffix}` exchange suffix. "
        f"All prices are in Indian Rupees (INR, ₹). "
    )

    return context
