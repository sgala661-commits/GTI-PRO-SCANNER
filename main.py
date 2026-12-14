
import os
import sys
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from angel_client import AngelClient
from universe import load_fno_universe
from scanner import scan_instrument
from telegram_alerts import send_summary, send_chart
from charts import make_chart
from options import option_view


IST = ZoneInfo("Asia/Kolkata")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

log = logging.getLogger("GTI")


def env_required(name):
    value = os.getenv(name, "").strip()

    if not value:
        raise RuntimeError(f"Missing GitHub Secret: {name}")

    return value


def main():

    now = datetime.now(IST)

    # Weekend par scanning nahi karni
    if now.weekday() >= 5:
        log.info("Weekend. Scanner exiting.")
        return

    # NSE market timing: 9:15 AM to 3:30 PM
    market_open = (
        (now.hour > 9 or (now.hour == 9 and now.minute >= 15))
        and
        (now.hour < 15 or (now.hour == 15 and now.minute <= 30))
    )

    scan_mode = "LIVE" if market_open else "AFTER-MARKET"

    log.info("GTI Scan Mode: %s", scan_mode)

    if market_open:
        log.info("Running LIVE market scan.")
    else:
        log.info("Running historical candle analysis for NEXT DAY WATCHLIST.")

    # Angel One connection
    client = AngelClient(
        api_key=env_required("ANGEL_API_KEY"),
        client_code=env_required("ANGEL_CLIENT_CODE"),
        pin=env_required("ANGEL_PIN"),
        totp_secret=env_required("ANGEL_TOTP_SECRET"),
    )

    client.login()

    log.info("Loading F&O stock universe from Angel One instrument master")

    universe = load_fno_universe()

    log.info("Universe contains %d F&O stocks", len(universe))

    signals = []
    errors = []

    # Scan all F&O stocks
    for idx, instrument in enumerate(universe, 1):

        try:
            result = scan_instrument(client, instrument)

            if result:

                result["scan_mode"] = scan_mode

                result["signal_type"] = (
                    "LIVE SIGNAL"
                    if market_open
                    else "NEXT DAY WATCHLIST"
                )

                result["option_view"] = option_view(result)

                signals.append(result)

            if idx % 25 == 0:
                log.info(
                    "Scanned %d/%d stocks; signals=%d",
                    idx,
                    len(universe),
                    len(signals)
                )

        except Exception as exc:

            log.warning(
                "Scan failed for %s: %s",
                instrument["symbol"],
                exc
            )

            errors.append({
                "symbol": instrument["symbol"],
                "error": str(exc)[:160]
            })

    # Highest score signals first
    signals.sort(
        key=lambda x: x.get("score", 0),
        reverse=True
    )

    log.info(
        "Scan complete. signals=%d errors=%d",
        len(signals),
        len(errors)
    )

    # Telegram summary
    send_summary(signals, errors, scan_mode)

    # Send charts with signals
    max_charts = int(os.getenv("MAX_CHARTS", "8"))

    for signal in signals[:max_charts]:

        try:
            chart_path = make_chart(signal)
            send_chart(chart_path, signal)

        except Exception as exc:

            log.warning(
                "Chart send failed for %s: %s",
                signal.get("symbol"),
                exc
            )

    log.info("GTI run finished. This program does not place orders.")


if __name__ == "__main__":

    try:
        main()

    except Exception:
        log.exception("GTI scanner stopped")
        sys.exit(1)

