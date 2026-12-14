
import os
import requests


def _credentials():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if not token or not chat_id:
        raise RuntimeError(
            "Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID GitHub Secret"
        )

    return token, chat_id


def send_summary(signals, errors, scan_mode="LIVE"):
    token, chat_id = _credentials()

    label = (
        "NEXT DAY WATCHLIST"
        if scan_mode == "AFTER-MARKET"
        else "LIVE SIGNALS"
    )

    if not signals:
        text = (
            f"GTI PRO V5 | {label}\n"
            f"No strong signals this run.\n"
            f"Scan errors: {len(errors)}"
        )

    else:
        lines = [
            f"GTI PRO V5 | {label}",
            f"Strong signals: {len(signals)} | Errors: {len(errors)}"
        ]

        for s in signals[:35]:
            lines.append(
                f'{s["symbol"]} | {s["signal"]} | '
                f'Entry: {s["entry"]:.2f} | '
                f'SL: {s["sl"]:.2f} | '
                f'T1: {s["targets"][0]:.2f} | '
                f'RSI: {s["rsi"]:.1f} | '
                f'{s["activity"]}'
            )

            lines.append(
                f'Options: {s["option_view"]["directional"]}'
            )

        text = "\n".join(lines)

    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={
            "chat_id": chat_id,
            "text": text
        },
        timeout=30
    )

    response.raise_for_status()


def send_chart(path, signal):
    token, chat_id = _credentials()

    mode = signal.get("scan_mode", "LIVE")

    label = (
        "NEXT DAY WATCHLIST"
        if mode == "AFTER-MARKET"
        else "LIVE SIGNAL"
    )

    caption = (
        f'{label}\n'
        f'{signal["symbol"]} | {signal["signal"]}\n'
        f'Entry: {signal["entry"]:.2f} | '
        f'SL: {signal["sl"]:.2f}\n'
        f'T1: {signal["targets"][0]:.2f} | '
        f'T2: {signal["targets"][1]:.2f} | '
        f'T3: {signal["targets"][2]:.2f}\n'
        f'5m: {signal["trend_5m"]} | '
        f'15m: {signal["trend_15m"]}\n'
        f'{signal["option_view"]["warning"]}'
    )

    with open(path, "rb") as photo:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendPhoto",
            data={
                "chat_id": chat_id,
                "caption": caption
            },
            files={"photo": photo},
            timeout=45
        )

    response.raise_for_status()

