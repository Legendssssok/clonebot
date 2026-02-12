import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

LOGS = logging.getLogger("bot")
LOGGER = logging.getLogger("BotLogger")
