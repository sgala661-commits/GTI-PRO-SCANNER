
import os
import time
import logging
import requests

from ai_assistant import ask_ai

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

log = logging.getLogger("GTI_TELEGRAM_AI")

BASE_URL = "https://api.telegram.org/bot{}"

POLL_TIMEOUT = 25


def get_config():

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    allowed_chat = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if not token or not allowed_chat:
        raise RuntimeError("Telegram secrets missing")

    return token, allowed_chat


def send_message(token, chat_id, text):

    url = BASE_URL.format(token) + "/sendMessage"

    # Telegram message limit
    text = str(text)

    for start in range(0, len(text), 4000):

        requests.post(
            url,
            json={
                "chat_id": chat_id,
                "text": text[start:start + 4000]
            },
            timeout=30
        ).raise_for_status()


def get_updates(token, offset):

    url = BASE_URL.format(token) + "/getUpdates"

    response = requests.get(
        url,
        params={
            "offset": offset,
            "timeout": POLL_TIMEOUT,
            "allowed_updates": '["message"]'
        },
        timeout=POLL_TIMEOUT + 10
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("ok"):
        raise RuntimeError("Telegram API error")

    return data.get("result", [])


def handle_message(token, allowed_chat, message):

    chat_id = str(message.get("chat", {}).get("id", ""))

    if chat_id != allowed_chat:
        log.warning("Unauthorized Telegram chat ignored")
        return

    question = message.get("text", "").strip()

    if not question:
        return

    if question.startswith("/start"):
        send_message(
            token,
            chat_id,
            "Welcome to GTI PRO V6 AI!\n\n"
            "Ask me about stocks, F&O, indicators, "
            "trading strategies and risk management."
        )
        return

    if question.startswith("/help"):
        send_message(
            token,
            chat_id,
            "GTI PRO AI Commands:\n"
            "/start - Start AI\n"
            "/help - Help\n\n"
            "Examples:\n"
            "RELIANCE analysis\n"
            "Explain fake breakout\n"
            "What is VWAP?\n"
            "Explain CE and PE risk"
        )
        return

    send_message(
        token,
        chat_id,
        "GTI AI is analysing your question..."
    )

    answer = ask_ai(question)

    send_message(token, chat_id, answer)


def main():

    token, allowed_chat = get_config()

    offset = None

    log.info("GTI PRO Telegram AI started")

    while True:

        try:

            updates = get_updates(token, offset)

            for update in updates:

                offset = update["update_id"] + 1

                message = update.get("message")

                if message:
                    handle_message(
                        token,
                        allowed_chat,
                        message
                    )

        except KeyboardInterrupt:
            log.info("Telegram AI stopped")
            break

        except Exception:
            log.exception("Telegram AI error")
            time.sleep(5)


if __name__ == "__main__":
    main()
