from __future__ import annotations

from dataclasses import dataclass

from domain.portfolio import PortfolioContent
from domain.video import Video


@dataclass(frozen=True)
class PortfolioView:
    content: PortfolioContent
    avatar_url: str
    latest_videos: tuple[Video, ...]
