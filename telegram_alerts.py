import os
import requests

def _credentials():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID GitHub Secret")
    return token, chat_id

def send_summary(signals, errors):
    token, chat_id = _credentials()
    if not signals:
        text = f"GTI PRO: No strong signals this run. Scan errors: {len(errors)}"
    else:
        mode = signals[0].get("scan_mode", "LIVE")
label = "NEXT DAY WATCHLIST" if mode == "AFTER-MARKET" else "LIVE SIGNALS"

lines = [f"GTI PRO V5 | {label} | Strong signals: {len(signals)} | Errors: {len(errors)}"]
        for s in signals[:35]:
            lines.append(
                f'{s["symbol"]} | {s["signal"]} | Entry {s["entry"]:.2f} | '
                f'SL {s["sl"]:.2f} | T1 {s["targets"][0]:.2f} | '
                f'RSI {s["rsi"]:.1f} | {s["activity"]}'
            )
            lines.append(f'Options: {s["option_view"]["directional"]}')
        text = "\n".join(lines)
    requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat_id, "text": text},
        timeout=30,
    ).raise_for_status()

def send_chart(path, signal):
    token, chat_id = _credentials()
    caption = (
        f'{signal["symbol"]} | {signal["signal"]}\n'
        f'Entry: {signal["entry"]:.2f} | SL: {signal["sl"]:.2f}\n'
        f'T1: {signal["targets"][0]:.2f} | T2: {signal["targets"][1]:.2f} | T3: {signal["targets"][2]:.2f}\n'
        f'5m: {signal["trend_5m"]} | 15m: {signal["trend_15m"]}\n'
        f'{signal["option_view"]["warning"]}'
    )
    with open(path, "rb") as photo:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendPhoto",
            data={"chat_id": chat_id, "caption": caption},
            files={"photo": photo},
            timeout=45,
        )
    response.raise_for_status()
