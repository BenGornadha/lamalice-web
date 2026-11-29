from pathlib import Path

from domain.video import ChannelSnapshot, PublishedDate, Video
from infrastructure.persistence.json_channel_cache import JsonChannelCache


def _build_snapshot() -> ChannelSnapshot:
    return ChannelSnapshot(
        avatar_url='https://example.com/avatar.jpg',
        videos=(
            Video(
                video_id='abc123',
                title='Clean Architecture en pratique',
                thumbnail_url='https://example.com/thumb.jpg',
                published_at=PublishedDate.from_iso8601('2026-08-01T08:00:29Z'),
            ),
        ),
    )


class TestJsonChannelCache:
    def test_returns_none_and_zero_timestamp_when_missing(self, tmp_path: Path) -> None:
        cache = JsonChannelCache(tmp_path / 'cache.json')
        assert cache.read() is None
        assert cache.last_updated_at() == 0.0

    def test_roundtrips_snapshot_and_timestamp(self, tmp_path: Path) -> None:
        cache = JsonChannelCache(tmp_path / 'cache.json')
        snapshot = _build_snapshot()

        cache.write(snapshot, timestamp=12345.5)

        assert cache.read() == snapshot
        assert cache.last_updated_at() == 12345.5

    def test_mark_attempt_updates_timestamp_while_preserving_existing_data(self, tmp_path: Path) -> None:
        cache = JsonChannelCache(tmp_path / 'cache.json')
        snapshot = _build_snapshot()
        cache.write(snapshot, timestamp=100.0)

        cache.mark_attempt(timestamp=500.0)

        assert cache.last_updated_at() == 500.0
        assert cache.read() == snapshot

    def test_handles_corrupted_json_gracefully(self, tmp_path: Path) -> None:
        cache_file = tmp_path / 'cache.json'
        cache_file.write_text('{not valid json', encoding='utf-8')
        cache = JsonChannelCache(cache_file)

        assert cache.read() is None
        assert cache.last_updated_at() == 0.0
