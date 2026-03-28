"""Indian market holiday calendar and trading day utilities.

Provides holiday dates for NSE/BSE and helper functions for
determining trading days in the Indian equity market.
"""

from datetime import datetime, timedelta, date
from typing import List, Optional
import pytz

IST = pytz.timezone("Asia/Kolkata")

# NSE/BSE holidays for recent and upcoming years
# These are official exchange holidays (not exhaustive - exchanges publish annually)
INDIAN_MARKET_HOLIDAYS = {
    2024: [
        date(2024, 1, 26),   # Republic Day
        date(2024, 3, 8),    # Maha Shivaratri
        date(2024, 3, 25),   # Holi
        date(2024, 3, 29),   # Good Friday
        date(2024, 4, 11),   # Id-Ul-Fitr (Ramadan)
        date(2024, 4, 14),   # Dr. Ambedkar Jayanti
        date(2024, 4, 17),   # Ram Navami
        date(2024, 4, 21),   # Mahavir Jayanti
        date(2024, 5, 1),    # Maharashtra Day
        date(2024, 5, 23),   # Buddha Purnima
        date(2024, 6, 17),   # Eid-Ul-Adha (Bakri Id)
        date(2024, 7, 17),   # Muharram
        date(2024, 8, 15),   # Independence Day
        date(2024, 9, 16),   # Milad-Un-Nabi
        date(2024, 10, 2),   # Mahatma Gandhi Jayanti
        date(2024, 10, 12),  # Dussehra
        date(2024, 11, 1),   # Diwali (Laxmi Pujan)
        date(2024, 11, 15),  # Guru Nanak Jayanti
        date(2024, 12, 25),  # Christmas
    ],
    2025: [
        date(2025, 1, 26),   # Republic Day
        date(2025, 2, 26),   # Maha Shivaratri
        date(2025, 3, 14),   # Holi
        date(2025, 3, 31),   # Id-Ul-Fitr (Ramadan)
        date(2025, 4, 10),   # Shri Mahavir Jayanti
        date(2025, 4, 14),   # Dr. Ambedkar Jayanti
        date(2025, 4, 18),   # Good Friday
        date(2025, 5, 1),    # Maharashtra Day
        date(2025, 5, 12),   # Buddha Purnima
        date(2025, 6, 7),    # Eid-Ul-Adha (Bakri Id)
        date(2025, 7, 6),    # Muharram
        date(2025, 8, 15),   # Independence Day
        date(2025, 8, 16),   # Janmashtami
        date(2025, 9, 5),    # Milad-Un-Nabi
        date(2025, 10, 2),   # Mahatma Gandhi Jayanti / Dussehra
        date(2025, 10, 21),  # Diwali (Laxmi Pujan)
        date(2025, 10, 22),  # Diwali Balipratipada
        date(2025, 11, 5),   # Guru Nanak Jayanti
        date(2025, 12, 25),  # Christmas
    ],
    2026: [
        date(2026, 1, 26),   # Republic Day
        date(2026, 2, 17),   # Maha Shivaratri
        date(2026, 3, 3),    # Holi
        date(2026, 3, 20),   # Id-Ul-Fitr
        date(2026, 4, 2),    # Ram Navami
        date(2026, 4, 3),    # Good Friday
        date(2026, 4, 14),   # Dr. Ambedkar Jayanti
        date(2026, 5, 1),    # Maharashtra Day / Buddha Purnima
        date(2026, 5, 27),   # Eid-Ul-Adha
        date(2026, 6, 25),   # Muharram
        date(2026, 8, 15),   # Independence Day
        date(2026, 8, 25),   # Milad-Un-Nabi
        date(2026, 10, 2),   # Mahatma Gandhi Jayanti
        date(2026, 10, 20),  # Dussehra
        date(2026, 11, 9),   # Diwali (Laxmi Pujan)
        date(2026, 11, 24),  # Guru Nanak Jayanti
        date(2026, 12, 25),  # Christmas
    ],
}


class IndianMarketCalendar:
    """Utility class for Indian market trading day calculations."""

    @staticmethod
    def is_holiday(check_date: date, year: Optional[int] = None) -> bool:
        """Check if a given date is an Indian market holiday."""
        yr = year or check_date.year
        holidays = INDIAN_MARKET_HOLIDAYS.get(yr, [])
        return check_date in holidays

    @staticmethod
    def is_trading_day(check_date: date) -> bool:
        """Check if a given date is a trading day (not weekend, not holiday)."""
        if check_date.weekday() >= 5:  # Saturday=5, Sunday=6
            return False
        return not IndianMarketCalendar.is_holiday(check_date)

    @staticmethod
    def get_previous_trading_day(from_date: date) -> date:
        """Get the most recent trading day before the given date."""
        d = from_date - timedelta(days=1)
        while not IndianMarketCalendar.is_trading_day(d):
            d -= timedelta(days=1)
        return d

    @staticmethod
    def get_next_trading_day(from_date: date) -> date:
        """Get the next trading day after the given date."""
        d = from_date + timedelta(days=1)
        while not IndianMarketCalendar.is_trading_day(d):
            d += timedelta(days=1)
        return d

    @staticmethod
    def get_trading_days_in_range(start: date, end: date) -> List[date]:
        """Get all trading days in a date range (inclusive)."""
        days = []
        d = start
        while d <= end:
            if IndianMarketCalendar.is_trading_day(d):
                days.append(d)
            d += timedelta(days=1)
        return days

    @staticmethod
    def is_market_open_now() -> bool:
        """Check if the Indian market is currently open."""
        now = datetime.now(IST)
        if not IndianMarketCalendar.is_trading_day(now.date()):
            return False
        market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
        market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
        return market_open <= now <= market_close

    @staticmethod
    def get_holidays_for_year(year: int) -> List[date]:
        """Get all market holidays for a given year."""
        return INDIAN_MARKET_HOLIDAYS.get(year, [])
