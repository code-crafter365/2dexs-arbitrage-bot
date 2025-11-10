import asyncio
import time
from exchanges.lighter import place_market_order as place_lighter_order, get_order_status as get_lighter_status
from exchanges.extended import place_market_order as place_extended_order, get_order_status as get_extended_status
from utils.logger import setup_logger
from utils.config import ORDER_SLICE_SIZE, TOTAL_ORDER_SIZE, SLICE_DELAY

logger = setup_logger("OrderManager")

async def execute_arbitrage(direction: str):
    """
    direction: "lighter_long" or "extended_long"
    """
    logger.info(f"🚀 Starting arbitrage: {direction}")
    slices = int(TOTAL_ORDER_SIZE / ORDER_SLICE_SIZE)

    tasks = []
    for i in range(slices):
        logger.info(f"[Slice {i + 1}/{slices}]")

        if direction == "lighter_long":
            tasks.append(execute_dual_order("buy", "sell"))  # Buy Lighter, Sell Extended
        elif direction == "extended_long":
            tasks.append(execute_dual_order("sell", "buy"))  # Sell Lighter, Buy Extended
        else:
            logger.error("❌ Invalid direction")
            return

        await asyncio.sleep(SLICE_DELAY)

    await asyncio.gather(*tasks)
    logger.info("✅ All slices processed.")


async def execute_dual_order(lighter_side, extended_side):
    """
    Place orders on both DEXes simultaneously.
    """
    try:
        loop = asyncio.get_event_loop()
        t0 = time.perf_counter()

        lighter_task = loop.run_in_executor(None, place_lighter_order, lighter_side, ORDER_SLICE_SIZE)
        extended_task = loop.run_in_executor(None, place_extended_order, extended_side, ORDER_SLICE_SIZE)

        lighter_result, extended_result = await asyncio.gather(lighter_task, extended_task)

        logger.info(f"[Execution] Lighter: {lighter_result}")
        logger.info(f"[Execution] Extended: {extended_result}")

        if lighter_result and extended_result:
            # Optional: Confirm fills
            lighter_order_id = lighter_result.get("id")
            extended_order_id = extended_result.get("id")

            status_lighter = get_lighter_status(lighter_order_id) if lighter_order_id else None
            status_extended = get_extended_status(extended_order_id) if extended_order_id else None

            logger.info(f"[Fill Status] Lighter: {status_lighter}")
            logger.info(f"[Fill Status] Extended: {status_extended}")

        else:
            logger.warning("⚠️ One or both orders failed.")

        logger.info(f"🕒 Time taken: {round(time.perf_counter() - t0, 3)}s")

    except Exception as e:
        logger.exception(f"❗ Exception in dual order: {e}")
