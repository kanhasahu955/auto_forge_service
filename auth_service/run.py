#!/usr/bin/env python3
"""Run auth service — uses config for reload, host, port, workers."""

import uvicorn

from app.core.config import get_config


def main():
    cfg = get_config()
    workers = 1 if cfg.reload else cfg.workers
    # Always use asyncio: uvloop + reload + spawn breaks on macOS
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
