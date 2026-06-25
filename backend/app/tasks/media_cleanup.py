from __future__ import annotations

import time
from pathlib import Path

from loguru import logger

from app.tasks.daily_aggregation import scheduler

# backend/app/tasks/media_cleanup.py → backend/
_BACKEND_ROOT = Path(__file__).resolve().parents[2]
_AUDIO_DIR = _BACKEND_ROOT / "app" / "audio_files"
_VIDEO_DIR = _BACKEND_ROOT / "app" / "video_files"


def cleanup_media_files(max_age_hours: int = 24) -> int:
    cutoff = time.time() - max_age_hours * 3600
    removed = 0
    for directory in (_AUDIO_DIR, _VIDEO_DIR):
        if not directory.exists():
            continue
        for f in directory.iterdir():
            if f.is_file() and f.stat().st_mtime < cutoff:
                try:
                    f.unlink()
                    removed += 1
                except OSError:
                    pass
    if removed:
        logger.info(f"媒体文件清理: 删除 {removed} 个超期文件（>{max_age_hours}h）")
    return removed
