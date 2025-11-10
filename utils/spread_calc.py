from exchanges.lighter import orderbook_lighter
from exchanges.extended import orderbook_extended

def calculate_spread():
    """
    Returns:
        dict: {
            'lighter_bid': float,
            'lighter_ask': float,
            'extended_bid': float,
            'extended_ask': float,
            'spread_lighter_long': float,
            'spread_extended_long': float
        }
    """
    lighter_bid = orderbook_lighter.get("bid", 0)
    lighter_ask = orderbook_lighter.get("ask", 0)
    extended_bid = orderbook_extended.get("bid", 0)
    extended_ask = orderbook_extended.get("ask", 0)

    if not all([lighter_bid, lighter_ask, extended_bid, extended_ask]):
        return None  # Incomplete orderbook

    # Spread when buying on Lighter (ask) and selling on Extended (bid)
    spread_lighter_long = ((extended_bid - lighter_ask) / lighter_ask) * 100

    # Spread when buying on Extended (ask) and selling on Lighter (bid)
    spread_extended_long = ((lighter_bid - extended_ask) / extended_ask) * 100

    return {
        "lighter_bid": lighter_bid,
        "lighter_ask": lighter_ask,
        "extended_bid": extended_bid,
        "extended_ask": extended_ask,
        "spread_lighter_long": round(spread_lighter_long, 4),
        "spread_extended_long": round(spread_extended_long, 4)
    }
