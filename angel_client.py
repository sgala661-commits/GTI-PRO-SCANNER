import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pyotp
from SmartApi import SmartConnect

IST = ZoneInfo("Asia/Kolkata")

class AngelClient:
    def __init__(self, api_key, client_code, pin, totp_secret):
        self.api_key = api_key
        self.client_code = client_code
        self.pin = pin
        self.totp_secret = totp_secret
        self.api = None

    def login(self):
        self.api = SmartConnect(api_key=self.api_key)
        totp = pyotp.TOTP(self.totp_secret).now()
        response = self.api.generateSession(self.client_code, self.pin, totp)
        if not isinstance(response, dict) or not response.get("status"):
            raise RuntimeError(f"Angel One login failed: {response}")
        return response

    def candles(self, token, interval, days=4):
        end = datetime.now(IST)
        start = end - timedelta(days=days)
        params = {
            "exchange": "NSE",
            "symboltoken": str(token),
            "interval": interval,
            "fromdate": start.strftime("%Y-%m-%d %H:%M"),
            "todate": end.strftime("%Y-%m-%d %H:%M"),
        }
        # Small pause between requests to reduce the chance of rate limiting.
        time.sleep(0.40)
        last_error = None
        for attempt in range(3):
            try:
                response = self.api.getCandleData(params)
                if not isinstance(response, dict) or not response.get("status"):
                    raise RuntimeError(str(response))
                rows = response.get("data") or []
                if len(rows) < 35:
                    raise RuntimeError(f"Not enough candles ({len(rows)}) for {interval}")
                return rows
            except Exception as exc:
                last_error = exc
                time.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"Candle request failed: {last_error}")
