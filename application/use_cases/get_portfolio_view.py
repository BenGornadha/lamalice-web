from __future__ import annotations

from application.dto import PortfolioView
from application.ports import ChannelCachePort, PortfolioContentPort
from application.use_cases.refresh_channel_snapshot import RefreshChannelSnapshot
from domain.video import ChannelSnapshot


class GetPortfolioView:
    def __init__(
        self,
        content_repository: PortfolioContentPort,
        cache: ChannelCachePort,
        refresher: RefreshChannelSnapshot,
        video_limit: int = 3,
    ) -> None:
        self._content_repository = content_repository
        self._cache = cache
        self._refresher = refresher
        self._video_limit = video_limit

    def execute(self) -> PortfolioView:
        content = self._content_repository.load()
        snapshot = self._resolve_snapshot()
        return PortfolioView(
            content=content,
            avatar_url=snapshot.resolve_avatar(content.profile.default_avatar_url),
            latest_videos=snapshot.latest(self._video_limit),
        )

    def _resolve_snapshot(self) -> ChannelSnapshot:
        if self._refresher.is_cache_fresh():
            return self._cache.read() or ChannelSnapshot()
        refreshed = self._refresher.execute()
        if refreshed is not None:
            return refreshed
        return self._cache.read() or ChannelSnapshot()
