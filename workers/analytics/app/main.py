"""Analytics worker — process usage, skill intelligence."""
import os
from typing import Any

import arq
import structlog

log = structlog.get_logger()


async def process_usage(ctx: dict[str, Any], user_id: str, event_type: str, payload: dict) -> None:
    """Process usage event for analytics. TODO: aggregate, skills."""
    log.info("process_usage", user_id=user_id, event_type=event_type)


class WorkerSettings:
    redis_settings = arq.connection.RedisSettings(host=os.getenv("REDIS_HOST", "localhost"), port=int(os.getenv("REDIS_PORT", "6379")))


if __name__ == "__main__":
    worker = arq.Worker(functions=[process_usage], redis_settings=WorkerSettings.redis_settings)
    arq.run_worker(worker)
