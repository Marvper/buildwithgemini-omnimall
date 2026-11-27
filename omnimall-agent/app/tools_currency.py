"""Currency Conversion tool using the free public Frankfurter API (from public-apis repository)."""

import os
from typing import Any, Dict, Optional
import requests


def convert_currency(
    amount: float,
    to_currency: str = "USD",
    from_currency: str = "EUR",
) -> Dict[str, Any]:
    """Converts price amounts between currencies (e.g. EUR prices to USD, GBP, JPY, CHF)
    using the official European Central Bank reference exchange rates via the free public Frankfurter API.

    Args:
        amount: The price amount to convert.
        to_currency: Target 3-letter currency code (e.g. 'USD', 'GBP', 'CHF', 'JPY'). Default is 'USD'.
        from_currency: Source 3-letter currency code. Default is 'EUR'.

    Returns:
        A dictionary with original amount, converted amount, exchange rate, and date.
    """
    to_curr = to_currency.upper().strip()
    from_curr = from_currency.upper().strip()

    if to_curr == from_curr:
        return {
            "status": "SUCCESS",
            "original_amount": amount,
            "converted_amount": round(amount, 2),
            "exchange_rate": 1.0,
            "from_currency": from_curr,
            "to_currency": to_curr,
        }

    # Optional custom API host from env var, defaulting to the free public endpoint
    api_base = os.getenv("FRANKFURTER_API_URL", "https://api.frankfurter.dev/v1")
    url = f"{api_base}/latest"
    params = {"amount": amount, "from": from_curr, "to": to_curr}

    try:
        response = requests.get(url, params=params, timeout=8)
        if response.status_code == 200:
            data = response.json()
            converted = data.get("rates", {}).get(to_curr)
            rate = round(converted / amount, 4) if (converted and amount) else None
            return {
                "status": "SUCCESS",
                "original_amount": amount,
                "from_currency": from_curr,
                "converted_amount": converted,
                "to_currency": to_curr,
                "exchange_rate": rate,
                "rates_date": data.get("date"),
                "source": "European Central Bank via Frankfurter Public API",
            }
        else:
            return {
                "status": "ERROR",
                "message": f"Frankfurter API returned status {response.status_code}: {response.text}",
            }
    except Exception as e:
        return {"status": "ERROR", "message": f"Currency conversion failed: {str(e)}"}
