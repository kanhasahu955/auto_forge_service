"""Code runner worker — execute submissions in Docker sandbox."""
import os
from typing import Any

import arq
import structlog

log = structlog.get_logger()


async def run_code(ctx: dict[str, Any], job_id: str, language: str, source_code: str, test_input: str) -> dict[str, Any]:
    """Execute code job. In prod: spawn Docker container, run, enforce limits."""
    log.info("run_code_start", job_id=job_id, language=language)
    # TODO: Docker sandbox, CPU/memory limits, timeout
    return {"job_id": job_id, "status": "passed", "output": "", "stderr": ""}


class WorkerSettings:
    redis_settings = arq.connection.RedisSettings(host=os.getenv("REDIS_HOST", "localhost"), port=int(os.getenv("REDIS_PORT", "6379")))


async def on_startup(ctx: dict) -> None:
    log.info("code_runner_worker_started")


async def on_shutdown(ctx: dict) -> None:
    log.info("code_runner_worker_stopped")


if __name__ == "__main__":
    worker = arq.Worker(
        functions=[run_code],
        on_startup=on_startup,
        on_shutdown=on_shutdown,
        redis_settings=WorkerSettings.redis_settings,
    )
    arq.run_worker(worker)
