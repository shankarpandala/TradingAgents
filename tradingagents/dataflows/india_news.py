"""India-specific news data fetching for TradingAgents.

Fetches news from Indian financial sources using yfinance search with
India-specific queries, and provides global news focused on Indian
macroeconomic factors (RBI, SEBI, FII/DII flows, INR, etc.).
"""

import yfinance as yf
from datetime import datetime
from dateutil.relativedelta import relativedelta
from .yfinance_news import _extract_article_data


def get_india_news(
    ticker: str,
    start_date: str,
    end_date: str,
) -> str:
    """Retrieve news for an Indian stock ticker, enriched with India-specific context.

    Uses yfinance for ticker-specific news plus supplementary India market searches
    for broader context on the company in Indian markets.

    Args:
        ticker: Stock ticker symbol (e.g., "RELIANCE.NS", "TCS.BO")
        start_date: Start date in yyyy-mm-dd format
        end_date: End date in yyyy-mm-dd format

    Returns:
        Formatted string containing news articles
    """
    try:
        stock = yf.Ticker(ticker)
        news = stock.get_news(count=20)

        # Extract base company name for supplementary searches
        base_symbol = ticker.split(".")[0] if "." in ticker else ticker

        # Supplementary India-specific searches
        india_queries = [
            f"{base_symbol} NSE BSE India",
            f"{base_symbol} SEBI quarterly results",
        ]

        supplementary_news = []
        seen_titles = set()

        for query in india_queries:
            try:
                search = yf.Search(
                    query=query,
                    news_count=5,
                    enable_fuzzy_query=True,
                )
                if search.news:
                    for article in search.news:
                        if "content" in article:
                            data = _extract_article_data(article)
                            title = data["title"]
                        else:
                            title = article.get("title", "")
                        if title and title not in seen_titles:
                            seen_titles.add(title)
                            supplementary_news.append(article)
            except Exception:
                continue

        # Combine ticker news with supplementary
        all_news = (news or []) + supplementary_news

        if not all_news:
            return f"No news found for {ticker}"

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")

        news_str = ""
        filtered_count = 0

        for article in all_news:
            data = _extract_article_data(article)

            if data["pub_date"]:
                pub_date_naive = data["pub_date"].replace(tzinfo=None)
                if not (start_dt <= pub_date_naive <= end_dt + relativedelta(days=1)):
                    continue

            # Deduplicate
            if data["title"] in seen_titles and article in (news or []):
                seen_titles.add(data["title"])

            news_str += f"### {data['title']} (source: {data['publisher']})\n"
            if data["summary"]:
                news_str += f"{data['summary']}\n"
            if data["link"]:
                news_str += f"Link: {data['link']}\n"
            news_str += "\n"
            filtered_count += 1

        if filtered_count == 0:
            return f"No news found for {ticker} between {start_date} and {end_date}"

        return f"## {ticker} India Market News, from {start_date} to {end_date}:\n\n{news_str}"

    except Exception as e:
        return f"Error fetching India news for {ticker}: {str(e)}"


def get_india_global_news(
    curr_date: str,
    look_back_days: int = 7,
    limit: int = 15,
) -> str:
    """Retrieve India-focused macroeconomic and market news.

    Searches for news about RBI policy, Indian economy, SEBI regulations,
    FII/DII flows, INR currency, and Indian market indices.

    Args:
        curr_date: Current date in yyyy-mm-dd format
        look_back_days: Number of days to look back
        limit: Maximum number of articles to return

    Returns:
        Formatted string containing India-focused global news articles
    """
    # India-specific search queries for macro/global news
    search_queries = [
        "RBI monetary policy repo rate India",
        "Indian stock market Nifty Sensex",
        "SEBI regulation India market",
        "FII FPI DII India investment flows",
        "India GDP inflation economic outlook",
        "INR rupee exchange rate",
        "India quarterly earnings results season",
        "India government budget fiscal policy",
    ]

    all_news = []
    seen_titles = set()

    try:
        for query in search_queries:
            try:
                search = yf.Search(
                    query=query,
                    news_count=5,
                    enable_fuzzy_query=True,
                )

                if search.news:
                    for article in search.news:
                        if "content" in article:
                            data = _extract_article_data(article)
                            title = data["title"]
                        else:
                            title = article.get("title", "")

                        if title and title not in seen_titles:
                            seen_titles.add(title)
                            all_news.append(article)
            except Exception:
                continue

            if len(all_news) >= limit:
                break

        if not all_news:
            return f"No India global news found for {curr_date}"

        curr_dt = datetime.strptime(curr_date, "%Y-%m-%d")
        start_dt = curr_dt - relativedelta(days=look_back_days)
        start_date = start_dt.strftime("%Y-%m-%d")

        news_str = ""
        for article in all_news[:limit]:
            if "content" in article:
                data = _extract_article_data(article)
                title = data["title"]
                publisher = data["publisher"]
                link = data["link"]
                summary = data["summary"]
            else:
                title = article.get("title", "No title")
                publisher = article.get("publisher", "Unknown")
                link = article.get("link", "")
                summary = ""

            news_str += f"### {title} (source: {publisher})\n"
            if summary:
                news_str += f"{summary}\n"
            if link:
                news_str += f"Link: {link}\n"
            news_str += "\n"

        return f"## India Market & Economy News, from {start_date} to {curr_date}:\n\n{news_str}"

    except Exception as e:
        return f"Error fetching India global news: {str(e)}"


def get_india_insider_transactions(
    ticker: str,
) -> str:
    """Get insider/promoter transactions for an Indian stock.

    In Indian markets, this includes SAST (Substantial Acquisition of Shares
    and Takeovers) disclosures and promoter holding changes.

    Args:
        ticker: Stock ticker symbol (e.g., "RELIANCE.NS")

    Returns:
        Formatted string containing insider transaction data
    """
    try:
        ticker_obj = yf.Ticker(ticker.upper())
        data = ticker_obj.insider_transactions

        if data is None or data.empty:
            # Try supplementary search for promoter holding changes
            base_symbol = ticker.split(".")[0] if "." in ticker else ticker
            try:
                search = yf.Search(
                    query=f"{base_symbol} promoter holding SEBI insider trading India",
                    news_count=5,
                    enable_fuzzy_query=True,
                )
                if search.news:
                    news_str = f"## Insider/Promoter Activity News for {ticker}:\n\n"
                    for article in search.news[:5]:
                        data_article = _extract_article_data(article)
                        news_str += f"### {data_article['title']} (source: {data_article['publisher']})\n"
                        if data_article["summary"]:
                            news_str += f"{data_article['summary']}\n"
                        news_str += "\n"
                    return news_str
            except Exception:
                pass
            return f"No insider transactions data found for symbol '{ticker}'"

        csv_string = data.to_csv()

        header = f"# Insider/Promoter Transactions data for {ticker.upper()}\n"
        header += f"# Note: In India, SEBI mandates disclosure of insider trades and promoter holding changes\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        return header + csv_string

    except Exception as e:
        return f"Error retrieving insider transactions for {ticker}: {str(e)}"
