from __future__ import annotations

from typing import Optional, Protocol

from domain.portfolio import PortfolioContent
from domain.video import ChannelSnapshot


class ClockPort(Protocol):
    def now(self) -> float: ...


class VideoCatalogPort(Protocol):
    def fetch_channel_snapshot(self, max_videos: int) -> ChannelSnapshot: ...


class ChannelCachePort(Protocol):
    def read(self) -> Optional[ChannelSnapshot]: ...

    def write(self, snapshot: ChannelSnapshot, timestamp: float) -> None: ...

    def last_updated_at(self) -> float: ...

    def mark_attempt(self, timestamp: float) -> None: ...


class PortfolioContentPort(Protocol):
    def load(self) -> PortfolioContent: ...
