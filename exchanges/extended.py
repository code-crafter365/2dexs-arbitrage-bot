import json
import websockets
import requests
from utils.logger import setup_logger
from utils.config import EXTENDED_API_KEY, SYMBOL

logger = setup_logger("Extended")

# Shared state for Extended orderbook
orderbook_extended = {
    "bid": 0.0,
    "ask": 0.0,
    "volume_bid": 0.0,
    "volume_ask": 0.0,
}

# === WebSocket connection ===

async def connect_extended_orderbook():
    url = "wss://api.extended.exchange"
    try:
        async with websockets.connect(url) as ws:
            await ws.send(json.dumps({
                "method": "subscribe",
                "params": {
                    "channel": "orderbook",
                    "market": SYMBOL
                }
            }))
            async for msg in ws:
                handle_orderbook(json.loads(msg))
    except Exception as e:
        logger.error(f"WebSocket connection error: {e}")

def handle_orderbook(data):
    if "bids" in data and "asks" in data:
        try:
            orderbook_extended["bid"] = float(data["bids"][0][0])
            orderbook_extended["ask"] = float(data["asks"][0][0])
            orderbook_extended["volume_bid"] = float(data["bids"][0][1])
            orderbook_extended["volume_ask"] = float(data["asks"][0][1])
            logger.debug(f"Updated orderbook: bid={orderbook_extended['bid']}, ask={orderbook_extended['ask']}")
        except (IndexError, ValueError) as e:
            logger.warning(f"Error parsing orderbook data: {e}")

# === REST API Execution ===
API_BASE = "https://api.extended.exchange"  
API_KEY = EXTENDED_API_KEY
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def place_market_order(side: str, size: float, symbol=SYMBOL):
    """
    Place a market order on Extended DEX.
    """
    url = f"{API_BASE}/v1/order"
    data = {
        "symbol": symbol,
        "side": side.upper(),  # "BUY" or "SELL"
        "type": "MARKET",
        "size": size
    }

    try:
        response = requests.post(url, headers=HEADERS, json=data)
        if response.status_code == 200:
            logger.info(f"[Extended] Market order placed: side={side}, size={size}")
            return response.json()  # Contains order_id, status, etc.
        else:
            logger.error(f"[Extended] Order failed: {response.status_code}, {response.text}")
            return None
    except Exception as e:
        logger.error(f"[Extended] Order error: {e}")
        return None

def get_order_status(order_id: str):
    """
    Fetch order status (filled, partial, etc.).
    """
    url = f"{API_BASE}/v1/order/{order_id}"
    try:
        response = requests.get(url, headers=HEADERS)
        if response.status_code == 200:
            return response.json()
        else:
            logger.error(f"[Extended] Status error: {response.status_code}")
            return None
    except Exception as e:
        logger.error(f"[Extended] Exception in get_order_status: {e}")
        return None
