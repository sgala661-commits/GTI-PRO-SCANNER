
import requests

MASTER_URL = "https://margincalculator.angelone.in/OpenAPI_File/files/OpenAPIScripMaster.json"


def load_fno_universe():

    response = requests.get(MASTER_URL, timeout=45)
    response.raise_for_status()

    instruments = response.json()

    # Identify F&O stock names from FUTSTK contracts
    fno_names = set()

    for item in instruments:

        if (
            item.get("exch_seg") == "NFO"
            and item.get("instrumenttype") == "FUTSTK"
        ):

            name = str(item.get("name", "")).strip().upper()

            if name:
                fno_names.add(name)

    # Map F&O stocks to NSE cash EQ tokens
    cash = {}

    for item in instruments:

        if (
            item.get("exch_seg") == "NSE"
            and str(item.get("symbol", "")).upper().endswith("-EQ")
        ):

            name = str(
                item.get("name")
                or item.get("symbol", "").replace("-EQ", "")
            ).strip().upper()

            token = item.get("token")

            if name and token:

                cash[name] = {
                    "symbol": name,
                    "tradingsymbol": item.get("symbol"),
                    "token": str(token),
                    "exchange": "NSE",
                }

    universe = [
        cash[name]
        for name in sorted(fno_names)
        if name in cash
    ]

    if not universe:
        raise RuntimeError(
            "Could not build F&O stock universe from instrument master."
        )

    return universe

