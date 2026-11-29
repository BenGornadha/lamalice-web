from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import Optional

from application.ports import ChannelCachePort, ClockPort, VideoCatalogPort
from domain.video import ChannelSnapshot

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CachePolicy:
    ttl_seconds: int = 24 * 3600
    min_retry_interval_seconds: int = 5 * 60
    fetch_limit: int = 20


class RefreshChannelSnapshot:
    def __init__(
        self,
        catalog: VideoCatalogPort,
        cache: ChannelCachePort,
        clock: ClockPort,
        policy: CachePolicy = CachePolicy(),
    ) -> None:
        self._catalog = catalog
        self._cache = cache
        self._clock = clock
        self._policy = policy

    def is_cache_fresh(self) -> bool:
        elapsed = self._clock.now() - self._cache.last_updated_at()
        return elapsed < self._policy.ttl_seconds and self._cache.read() is not None

    def execute(self, force: bool = False) -> Optional[ChannelSnapshot]:
        if not force and self._is_in_cooldown():
            return None
        return self._fetch_and_store()

    def _is_in_cooldown(self) -> bool:
        elapsed = self._clock.now() - self._cache.last_updated_at()
        return elapsed < self._policy.min_retry_interval_seconds

    def _fetch_and_store(self) -> Optional[ChannelSnapshot]:
        try:
            fetched = self._catalog.fetch_channel_snapshot(self._policy.fetch_limit)
        except Exception as exc:
            logger.warning('YouTube refresh failed; activating retry cooldown: %s', exc)
            self._cache.mark_attempt(self._clock.now())
            return None
        merged = self._preserve_existing_avatar(fetched)
        self._cache.write(merged, self._clock.now())
        return merged

    def _preserve_existing_avatar(self, fetched: ChannelSnapshot) -> ChannelSnapshot:
        if fetched.avatar_url:
            return fetched
        previous = self._cache.read()
        if not previous or not previous.avatar_url:
            return fetched
        return ChannelSnapshot(videos=fetched.videos, avatar_url=previous.avatar_url)
