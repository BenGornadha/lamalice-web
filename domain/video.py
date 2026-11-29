from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import re
from typing import Optional

from domain.validation import require_http_url, require_non_empty

DEFAULT_SHORT_THRESHOLD_SECONDS = 180
ISO_DURATION_PATTERN = re.compile(r'^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$')

FRENCH_MONTHS: dict[int, str] = {
    1: 'janv.',
    2: 'févr.',
    3: 'mars',
    4: 'avr.',
    5: 'mai',
    6: 'juin',
    7: 'juil.',
    8: 'août',
    9: 'sept.',
    10: 'oct.',
    11: 'nov.',
    12: 'déc.',
}


@dataclass(frozen=True)
class VideoDuration:
    total_seconds: int

    def __post_init__(self) -> None:
        if self.total_seconds < 0:
            raise ValueError('total_seconds must be non-negative')

    @classmethod
    def from_iso8601(cls, raw: str) -> VideoDuration:
        match = ISO_DURATION_PATTERN.match(raw)
        if not match or not any(match.groups()):
            raise ValueError(f'Invalid ISO 8601 duration: {raw!r}')
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = int(match.group(3) or 0)
        return cls(total_seconds=hours * 3600 + minutes * 60 + seconds)

    def is_short(self, threshold_seconds: int = DEFAULT_SHORT_THRESHOLD_SECONDS) -> bool:
        return self.total_seconds < threshold_seconds


@dataclass(frozen=True)
class PublishedDate:
    value: datetime

    @classmethod
    def from_iso8601(cls, raw: str) -> PublishedDate:
        require_non_empty(raw, 'published_at')
        normalized = raw.replace('Z', '+00:00')
        return cls(value=datetime.fromisoformat(normalized))

    @classmethod
    def try_from_iso8601(cls, raw: str) -> Optional[PublishedDate]:
        if not raw:
            return None
        try:
            return cls.from_iso8601(raw)
        except ValueError:
            return None

    def to_iso8601(self) -> str:
        return self.value.isoformat()

    def format_french(self) -> str:
        month_label = FRENCH_MONTHS[self.value.month]
        return f'{self.value.day:02d} {month_label} {self.value.year}'


@dataclass(frozen=True)
class Video:
    video_id: str
    title: str
    thumbnail_url: str
    published_at: Optional[PublishedDate] = None

    def __post_init__(self) -> None:
        require_non_empty(self.video_id, 'video_id')
        require_non_empty(self.title, 'title')
        require_http_url(self.thumbnail_url, 'thumbnail_url')

    @property
    def watch_url(self) -> str:
        return f'https://www.youtube.com/watch?v={self.video_id}'

    @property
    def formatted_date(self) -> str:
        if not self.published_at:
            return ''
        return self.published_at.format_french()


@dataclass(frozen=True)
class ChannelSnapshot:
    videos: tuple[Video, ...] = ()
    avatar_url: str = ''

    def latest(self, limit: int) -> tuple[Video, ...]:
        if limit <= 0:
            return ()
        return self.videos[:limit]

    def resolve_avatar(self, fallback_url: str) -> str:
        return self.avatar_url or fallback_url
