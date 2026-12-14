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

        last_error = None

        for attempt in range(4):
            try:
                # Reduce API request frequency
                time.sleep(1.8)

                response = self.api.getCandleData(params)

                if not isinstance(response, dict):
                    raise RuntimeError(str(response))

                if not response.get("status"):
                    raise RuntimeError(str(response))

                rows = response.get("data") or []

                if len(rows) < 35:
                    raise RuntimeError(
                        f"Not enough candles: {len(rows)}"
                    )

                return rows

            except Exception as exc:
                last_error = exc
                error_text = str(exc).lower()

                if "rate" in error_text or "access denied" in error_text:
                    wait_time = min(10 * (attempt + 1), 40)
                else:
                    wait_time = 3 * (attempt + 1)

                time.sleep(wait_time)

        raise RuntimeError(
            f"Candle request failed after retries: {last_error}"
        )

