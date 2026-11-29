from __future__ import annotations

import logging
from typing import Callable, Optional
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler

logger = logging.getLogger(__name__)


class DailyRefreshScheduler:
    def __init__(
        self,
        job: Callable[[], object],
        hour: int = 9,
        minute: int = 0,
        timezone: str = 'Europe/Paris',
    ) -> None:
        self._job = job
        self._hour = hour
        self._minute = minute
        self._timezone = timezone
        self._scheduler: Optional[BackgroundScheduler] = None

    def start(self) -> None:
        if self._scheduler is not None:
            return
        scheduler = BackgroundScheduler(timezone=ZoneInfo(self._timezone))
        scheduler.add_job(self._job, 'cron', hour=self._hour, minute=self._minute)
        scheduler.start()
        self._scheduler = scheduler
        logger.info('Daily refresh scheduled at %02d:%02d (%s).', self._hour, self._minute, self._timezone)

    def shutdown(self) -> None:
        if self._scheduler is None:
            return
        self._scheduler.shutdown(wait=False)
        self._scheduler = None
