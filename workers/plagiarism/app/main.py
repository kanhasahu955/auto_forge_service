"""Plagiarism worker — code similarity, AI-use detection."""
import os
from typing import Any

import arq
import structlog

log = structlog.get_logger()


async def analyze_similarity(ctx: dict[str, Any], submission_id: str, assessment_id: str) -> dict[str, Any]:
    """Compare submissions for similarity. TODO: Moss, JPlag, or custom."""
    log.info("analyze_similarity", submission_id=submission_id, assessment_id=assessment_id)
    return {"submission_id": submission_id, "similarity_score": 0.0, "pairs": []}


class WorkerSettings:
    redis_settings = arq.connection.RedisSettings(host=os.getenv("REDIS_HOST", "localhost"), port=int(os.getenv("REDIS_PORT", "6379")))


if __name__ == "__main__":
    worker = arq.Worker(functions=[analyze_similarity], redis_settings=WorkerSettings.redis_settings)
    arq.run_worker(worker)
