def option_view(signal):
    # Underlying direction only. No live option chain/IV/Greeks/lot-size/margin data is used here.
    if signal["side"] == "BUY":
        directional = "CE BUY watch / PE BUY avoid"
        selling = "CE SELL / PE SELL: chain and hedge validation required; no executable signal"
    else:
        directional = "PE BUY watch / CE BUY avoid"
        selling = "PE SELL / CE SELL: chain and hedge validation required; no executable signal"
    return {
        "directional": directional,
        "selling": selling,
        "warning": "Underlying-only view; confirm option chain, liquidity, IV, expiry, lot size and margin before any option trade."
    }
