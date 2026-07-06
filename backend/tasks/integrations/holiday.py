"""
Real public holiday data using Nager.Date — free, no API key required.
Docs: https://date.nager.at/Api
"""

import datetime
import requests


def check_holidays(month_or_range, region="US"):
    year = datetime.date.today().year

    try:
        response = requests.get(
            f"https://date.nager.at/api/v3/PublicHolidays/{year}/{region}",
            timeout=5,
        )
        if response.status_code != 200:
            return f"Could not fetch holiday calendar for region '{region}'."

        holidays = response.json()
        today_str = datetime.date.today().isoformat()
        upcoming = [h for h in holidays if h["date"] >= today_str]

        if not upcoming:
            return f"No more public holidays found for {region} this year."

        lines = [f"{h['date']}: {h['localName']}" for h in upcoming[:5]]
        return "; ".join(lines)

    except requests.RequestException:
        return "Holiday calendar service is unavailable right now."