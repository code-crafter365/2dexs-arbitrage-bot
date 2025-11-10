import asyncio
from exchanges.lighter import connect_lighter_orderbook
from exchanges.extended import connect_extended_orderbook
from execution.order_manager import execute_arbitrage
from utils.logger import setup_logger
from utils.config import TARGET_SPREAD, SPREAD_CHECK_INTERVAL
from utils.spread_calc import calculate_spread

logger = setup_logger("Main")

# === Async Task to Monitor Spreads ===
async def monitor_spread():
    while True:
        spread = calculate_spread()
        if not spread:
            logger.warning("Incomplete order book, skipping.")
            await asyncio.sleep(SPREAD_CHECK_INTERVAL)
            continue

        logger.info(
            f"Spread → LighterLong: {spread['spread_lighter_long']}% | "
            f"ExtendedLong: {spread['spread_extended_long']}%"
        )

        # Decision Logic
        if spread["spread_lighter_long"] >= TARGET_SPREAD:
            logger.info("🚀 Executing Arbitrage: LONG Lighter / SHORT Extended")
            await execute_arbitrage("lighter_long")

        elif spread["spread_extended_long"] >= TARGET_SPREAD:
            logger.info("🚀 Executing Arbitrage: SHORT Lighter / LONG Extended")
            await execute_arbitrage("extended_long")

        await asyncio.sleep(SPREAD_CHECK_INTERVAL)

# === Entry Point ===
async def main():
    logger.info("📡 Starting arbitrage bot...")

    try:
        await asyncio.gather(
            connect_lighter_orderbook(),
            connect_extended_orderbook(),
            monitor_spread()
        )
    except Exception as e:
        logger.error(f"Bot crashed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
