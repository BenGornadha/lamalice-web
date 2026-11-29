from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

from application.use_cases.get_portfolio_view import GetPortfolioView
from application.use_cases.refresh_channel_snapshot import CachePolicy, RefreshChannelSnapshot
from infrastructure.content.static_portfolio_repository import StaticPortfolioRepository
from infrastructure.persistence.json_channel_cache import JsonChannelCache
from infrastructure.system.clock import SystemClock
from infrastructure.system.scheduler import DailyRefreshScheduler
from infrastructure.youtube.credentials import YouTubeCredentials
from infrastructure.youtube.youtube_api_gateway import YouTubeApiGateway
from presentation.theme.palette import ColorPalette, DEFAULT_PALETTE


@dataclass(frozen=True)
class AppConfig:
    port: int
    youtube_credentials: YouTubeCredentials
    cache_path: Path = Path('youtube_channel_cache.json')
    cache_ttl_seconds: int = 24 * 3600
    min_retry_interval_seconds: int = 5 * 60
    refresh_hour: int = 9
    refresh_minute: int = 0
    timezone: str = 'Europe/Paris'

    @classmethod
    def from_env(cls) -> AppConfig:
        load_dotenv()
        return cls(
            port=int(os.getenv('PORT', '8080')),
            youtube_credentials=YouTubeCredentials(
                api_key=os.getenv('YOUTUBE_API_KEY', ''),
                channel_id=os.getenv('YOUTUBE_CHANNEL_ID', ''),
            ),
            cache_path=Path(os.getenv('YOUTUBE_CACHE_PATH', 'youtube_channel_cache.json')),
        )


@dataclass(frozen=True)
class ApplicationContainer:
    config: AppConfig
    get_portfolio_view: GetPortfolioView
    refresh_channel_snapshot: RefreshChannelSnapshot
    scheduler: DailyRefreshScheduler
    palette: ColorPalette
    page_title: str


def _build_refresher(config: AppConfig, cache: JsonChannelCache) -> RefreshChannelSnapshot:
    policy = CachePolicy(
        ttl_seconds=config.cache_ttl_seconds,
        min_retry_interval_seconds=config.min_retry_interval_seconds,
    )
    return RefreshChannelSnapshot(
        catalog=YouTubeApiGateway(credentials=config.youtube_credentials),
        cache=cache,
        clock=SystemClock(),
        policy=policy,
    )


def create_application(config: Optional[AppConfig] = None) -> ApplicationContainer:
    resolved_config = config or AppConfig.from_env()
    cache = JsonChannelCache(cache_path=resolved_config.cache_path)
    refresher = _build_refresher(resolved_config, cache)
    content_repository = StaticPortfolioRepository()
    scheduler = DailyRefreshScheduler(
        job=lambda: refresher.execute(force=True),
        hour=resolved_config.refresh_hour,
        minute=resolved_config.refresh_minute,
        timezone=resolved_config.timezone,
    )
    return ApplicationContainer(
        config=resolved_config,
        get_portfolio_view=GetPortfolioView(content_repository, cache, refresher),
        refresh_channel_snapshot=refresher,
        scheduler=scheduler,
        palette=DEFAULT_PALETTE,
        page_title=content_repository.load().page_title,
    )
