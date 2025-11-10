import os
from dotenv import load_dotenv
import yaml

# Load .env variables
load_dotenv()

# Load config.yaml
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

# Access API keys from environment variables
LIGHTER_API_KEY = os.getenv("LIGHTER_API_KEY")
EXTENDED_API_KEY = os.getenv("EXTENDED_API_KEY")

# Config parameters from YAML
SYMBOL = config.get("symbol", "ETH/USDC")
ORDER_SLICE_SIZE = config.get("order_slice_size", 5.0)
TOTAL_ORDER_SIZE = config.get("total_order_size", 50.0)
SLICE_DELAY = config.get("slice_delay", 0.3)
TARGET_SPREAD = config.get("target_spread", 0.15)
SPREAD_CHECK_INTERVAL = config.get("spread_check_interval", 0.5)
