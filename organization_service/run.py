#!/usr/bin/env python3
"""Run organization service."""

import uvicorn

from app.core.config import get_config


def main():
    cfg = get_config()
    workers = 1 if cfg.reload else cfg.workers
    uvicorn.run(
        "app.main:app",
        host=cfg.host,
        port=cfg.port,
        reload=cfg.reload,
        workers=workers,
        loop="asyncio",
        log_level=cfg.log_level.lower(),
    )


if __name__ == "__main__":
    main()
