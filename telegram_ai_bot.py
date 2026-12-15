
def main():

    import time

    token, allowed_chat = get_config()

    offset = None
    start_time = time.monotonic()
    max_runtime = 210

    log.info("GTI PRO Telegram AI polling started")

    while time.monotonic() - start_time < max_runtime:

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

        except Exception:
            log.exception("Telegram AI polling error")
            time.sleep(5)

    log.info("GTI PRO Telegram AI polling completed")


if __name__ == "__main__":
    main()

