from __future__ import annotations

from typing import Optional

from application.use_cases.get_portfolio_view import GetPortfolioView
from application.use_cases.refresh_channel_snapshot import CachePolicy, RefreshChannelSnapshot
from domain.portfolio import (
    CreatorProfile,
    EngineeringPillar,
    GameShowcase,
    NavigationItem,
    PortfolioContent,
    SectionCopy,
    SocialLink,
    SystemPrompt,
)
from domain.video import ChannelSnapshot, PublishedDate, Video


class FakeClock:
    def __init__(self, current_time: float = 10_000.0) -> None:
        self._now = current_time

    def now(self) -> float:
        return self._now

    def advance(self, seconds: float) -> None:
        self._now += seconds


class InMemoryChannelCache:
    def __init__(
        self,
        snapshot: Optional[ChannelSnapshot] = None,
        timestamp: float = 0.0,
    ) -> None:
        self.snapshot = snapshot
        self.timestamp = timestamp
        self.mark_attempt_calls = 0

    def read(self) -> Optional[ChannelSnapshot]:
        return self.snapshot

    def write(self, snapshot: ChannelSnapshot, timestamp: float) -> None:
        self.snapshot = snapshot
        self.timestamp = timestamp

    def last_updated_at(self) -> float:
        return self.timestamp

    def mark_attempt(self, timestamp: float) -> None:
        self.timestamp = timestamp
        self.mark_attempt_calls += 1


class FakeVideoCatalog:
    def __init__(self, snapshot: Optional[ChannelSnapshot] = None, error: Optional[Exception] = None) -> None:
        self._snapshot = snapshot or ChannelSnapshot()
        self._error = error
        self.call_count = 0

    def fetch_channel_snapshot(self, max_videos: int) -> ChannelSnapshot:
        self.call_count += 1
        if self._error:
            raise self._error
        return self._snapshot


class StubPortfolioContentRepository:
    def load(self) -> PortfolioContent:
        return PortfolioContent(
            page_title='LaMaliceCode',
            meta_description='Clean Code',
            profile=CreatorProfile(
                site_name='LaMaliceCode',
                author_name='Benjamin Gornadha',
                handle='@LaMaliceCode',
                role_title='Software Engineer',
                brand_motto='Clean Code · SOLID',
                headline='Du code propre',
                bio='Bio',
                profile_summary='Summary',
                email='lamalicecode@gmail.com',
                default_avatar_url='https://example.com/fallback-avatar.jpg',
                keywords=('Clean Code', 'SOLID', 'SRP'),
                pillars=(EngineeringPillar('01', 'SRP', 'Desc'),),
                youtube_url='https://youtube.com/@LaMaliceCode',
                linkedin_url='https://linkedin.com/in/test',
                github_url='https://github.com/BenGornadha',
                footer_signature='Clean Code · SOLID',
            ),
            navigation=(NavigationItem('À propos', 'hero'),),
            videos_copy=SectionCopy('YouTube', 'Vidéos', 'Sous-titre'),
            prompts_copy=SectionCopy('IA', 'Prompts', 'Sous-titre'),
            prompts=(
                SystemPrompt('Clean Code', 'FR', 'fr', 'Desc', ('SRP',), 'Contenu complet'),
            ),
            game=GameShowcase(
                name='Hero Line TD',
                category_badge='Mobile Game',
                availability_badge='Gratuit',
                tagline='Line Tower Wars',
                quote='Pari',
                description='Desc',
                discord_url='https://discord.gg/test',
            ),
            contact_copy=SectionCopy('Contact', 'Restons en contact', 'Écris-moi'),
            contact_links=(SocialLink('GitHub', 'https://github.com/BenGornadha', 'code'),),
        )


def _sample_videos(count: int = 4) -> tuple[Video, ...]:
    return tuple(
        Video(
            video_id=f'vid-{i}',
            title=f'Vidéo {i}',
            thumbnail_url=f'https://example.com/thumb-{i}.jpg',
            published_at=PublishedDate.from_iso8601('2026-08-01T08:00:29Z'),
        )
        for i in range(count)
    )


class TestRefreshChannelSnapshot:
    def test_fetches_and_caches_snapshot_when_cold(self) -> None:
        clock = FakeClock(5_000.0)
        cache = InMemoryChannelCache()
        fresh = ChannelSnapshot(videos=_sample_videos(2), avatar_url='https://example.com/new.jpg')
        catalog = FakeVideoCatalog(snapshot=fresh)
        use_case = RefreshChannelSnapshot(catalog=catalog, cache=cache, clock=clock)

        result = use_case.execute()

        assert result == fresh
        assert cache.read() == fresh
        assert cache.last_updated_at() == 5_000.0

    def test_respects_cooldown_unless_forced(self) -> None:
        clock = FakeClock(1_000.0)
        cache = InMemoryChannelCache(timestamp=900.0)
        catalog = FakeVideoCatalog(snapshot=ChannelSnapshot(videos=_sample_videos(1)))
        policy = CachePolicy(ttl_seconds=3600, min_retry_interval_seconds=300)
        use_case = RefreshChannelSnapshot(catalog=catalog, cache=cache, clock=clock, policy=policy)

        assert use_case.execute(force=False) is None
        assert catalog.call_count == 0

        forced = use_case.execute(force=True)
        assert forced is not None
        assert catalog.call_count == 1

    def test_records_circuit_breaker_attempt_on_catalog_failure(self) -> None:
        clock = FakeClock(2_000.0)
        stale = ChannelSnapshot(videos=_sample_videos(1), avatar_url='https://example.com/old.jpg')
        cache = InMemoryChannelCache(snapshot=stale, timestamp=0.0)
        catalog = FakeVideoCatalog(error=RuntimeError('YouTube quota exceeded'))
        use_case = RefreshChannelSnapshot(catalog=catalog, cache=cache, clock=clock)

        result = use_case.execute()

        assert result is None
        assert cache.mark_attempt_calls == 1
        assert cache.last_updated_at() == 2_000.0
        assert cache.read() == stale

    def test_preserves_existing_avatar_when_refresh_returns_empty_avatar(self) -> None:
        clock = FakeClock(5_000.0)
        previous = ChannelSnapshot(videos=(), avatar_url='https://example.com/kept.jpg')
        cache = InMemoryChannelCache(snapshot=previous, timestamp=0.0)
        catalog = FakeVideoCatalog(snapshot=ChannelSnapshot(videos=_sample_videos(1), avatar_url=''))
        use_case = RefreshChannelSnapshot(catalog=catalog, cache=cache, clock=clock)

        result = use_case.execute()

        assert result is not None
        assert result.avatar_url == 'https://example.com/kept.jpg'


class TestGetPortfolioView:
    def test_uses_fresh_cache_without_calling_catalog(self) -> None:
        clock = FakeClock(1_500.0)
        cached = ChannelSnapshot(videos=_sample_videos(4), avatar_url='https://example.com/live.jpg')
        cache = InMemoryChannelCache(snapshot=cached, timestamp=1_000.0)
        catalog = FakeVideoCatalog()
        refresher = RefreshChannelSnapshot(catalog=catalog, cache=cache, clock=clock)
        use_case = GetPortfolioView(
            content_repository=StubPortfolioContentRepository(),
            cache=cache,
            refresher=refresher,
            video_limit=3,
        )

        view = use_case.execute()

        assert catalog.call_count == 0
        assert len(view.latest_videos) == 3
        assert view.avatar_url == 'https://example.com/live.jpg'

    def test_refreshes_when_cache_is_expired(self) -> None:
        clock = FakeClock(100_000.0)
        cache = InMemoryChannelCache(snapshot=None, timestamp=0.0)
        fresh = ChannelSnapshot(videos=_sample_videos(5), avatar_url='https://example.com/fresh.jpg')
        catalog = FakeVideoCatalog(snapshot=fresh)
        refresher = RefreshChannelSnapshot(catalog=catalog, cache=cache, clock=clock)
        use_case = GetPortfolioView(
            content_repository=StubPortfolioContentRepository(),
            cache=cache,
            refresher=refresher,
            video_limit=3,
        )

        view = use_case.execute()

        assert catalog.call_count == 1
        assert len(view.latest_videos) == 3
        assert view.avatar_url == 'https://example.com/fresh.jpg'

    def test_falls_back_to_stale_videos_and_default_avatar_when_refresh_fails(self) -> None:
        clock = FakeClock(100_000.0)
        stale = ChannelSnapshot(videos=_sample_videos(2), avatar_url='')
        cache = InMemoryChannelCache(snapshot=stale, timestamp=100.0)
        catalog = FakeVideoCatalog(error=RuntimeError('offline'))
        refresher = RefreshChannelSnapshot(catalog=catalog, cache=cache, clock=clock)
        use_case = GetPortfolioView(
            content_repository=StubPortfolioContentRepository(),
            cache=cache,
            refresher=refresher,
            video_limit=3,
        )

        view = use_case.execute()

        assert len(view.latest_videos) == 2
        assert view.avatar_url == 'https://example.com/fallback-avatar.jpg'
