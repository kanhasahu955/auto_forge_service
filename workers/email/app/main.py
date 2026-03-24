"""Email worker — notifications, invites."""
import os
from typing import Any

import arq
import structlog

log = structlog.get_logger()


async def send_notification(ctx: dict[str, Any], to: str, subject: str, template: str, context: dict) -> None:
    """Send templated email. TODO: FastAPI-Mail, templates."""
    log.info("send_notification", to=to, subject=subject, template=template)


class WorkerSettings:
    redis_settings = arq.connection.RedisSettings(host=os.getenv("REDIS_HOST", "localhost"), port=int(os.getenv("REDIS_PORT", "6379")))


if __name__ == "__main__":
    worker = arq.Worker(functions=[send_notification], redis_settings=WorkerSettings.redis_settings)
    arq.run_worker(worker)
