import pytest

from domain.video import ChannelSnapshot, PublishedDate, Video, VideoDuration


class TestVideoDuration:
    def test_parses_minutes_and_seconds(self) -> None:
        duration = VideoDuration.from_iso8601('PT12M30S')
        assert duration.total_seconds == 750
        assert not duration.is_short()

    def test_parses_hours_without_marking_as_short(self) -> None:
        duration = VideoDuration.from_iso8601('PT1H2M15S')
        assert duration.total_seconds == 3735
        assert not duration.is_short()

    def test_parses_hours_only(self) -> None:
        duration = VideoDuration.from_iso8601('PT1H')
        assert duration.total_seconds == 3600
        assert not duration.is_short()

    def test_identifies_short_video_under_threshold(self) -> None:
        duration = VideoDuration.from_iso8601('PT59S')
        assert duration.total_seconds == 59
        assert duration.is_short()

    def test_rejects_malformed_duration(self) -> None:
        with pytest.raises(ValueError):
            VideoDuration.from_iso8601('invalid')

    def test_rejects_negative_seconds(self) -> None:
        with pytest.raises(ValueError):
            VideoDuration(total_seconds=-1)


class TestPublishedDate:
    def test_formats_iso_date_in_french(self) -> None:
        published = PublishedDate.from_iso8601('2026-08-01T08:00:29Z')
        assert published.format_french() == '01 août 2026'

    def test_formats_march_date_in_french(self) -> None:
        published = PublishedDate.from_iso8601('2026-03-02T16:08:54+00:00')
        assert published.format_french() == '02 mars 2026'

    def test_roundtrips_iso_serialization(self) -> None:
        published = PublishedDate.from_iso8601('2026-08-01T08:00:29Z')
        restored = PublishedDate.from_iso8601(published.to_iso8601())
        assert restored == published

    def test_try_parse_returns_none_on_invalid_input(self) -> None:
        assert PublishedDate.try_from_iso8601('') is None
        assert PublishedDate.try_from_iso8601('not-a-date') is None


class TestVideo:
    def test_builds_watch_url_and_formatted_date(self) -> None:
        video = Video(
            video_id='nFhj-jDsG_s',
            title='Clean Code en pratique',
            thumbnail_url='https://example.com/thumb.jpg',
            published_at=PublishedDate.from_iso8601('2026-08-01T08:00:29Z'),
        )
        assert video.watch_url == 'https://www.youtube.com/watch?v=nFhj-jDsG_s'
        assert video.formatted_date == '01 août 2026'

    def test_formatted_date_is_empty_when_missing(self) -> None:
        video = Video(
            video_id='abc123',
            title='Sans date',
            thumbnail_url='https://example.com/thumb.jpg',
        )
        assert video.formatted_date == ''

    def test_rejects_empty_video_id(self) -> None:
        with pytest.raises(ValueError):
            Video(video_id='  ', title='Titre', thumbnail_url='https://example.com/t.jpg')

    def test_rejects_empty_title(self) -> None:
        with pytest.raises(ValueError):
            Video(video_id='abc', title='', thumbnail_url='https://example.com/t.jpg')

    def test_rejects_non_http_thumbnail(self) -> None:
        with pytest.raises(ValueError):
            Video(video_id='abc', title='Titre', thumbnail_url='javascript:alert(1)')


class TestChannelSnapshot:
    def test_latest_slices_safely(self) -> None:
        videos = tuple(
            Video(video_id=f'id-{i}', title=f'Video {i}', thumbnail_url='https://example.com/t.jpg')
            for i in range(4)
        )
        snapshot = ChannelSnapshot(videos=videos, avatar_url='https://example.com/a.jpg')
        assert len(snapshot.latest(2)) == 2
        assert snapshot.latest(0) == ()

    def test_resolve_avatar_prefers_channel_avatar_over_fallback(self) -> None:
        snapshot = ChannelSnapshot(videos=(), avatar_url='https://example.com/live.jpg')
        assert snapshot.resolve_avatar('https://example.com/fallback.jpg') == 'https://example.com/live.jpg'

    def test_resolve_avatar_uses_fallback_when_missing(self) -> None:
        snapshot = ChannelSnapshot(videos=(), avatar_url='')
        assert snapshot.resolve_avatar('https://example.com/fallback.jpg') == 'https://example.com/fallback.jpg'
