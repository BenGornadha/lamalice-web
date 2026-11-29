from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Optional

from domain.video import ChannelSnapshot, PublishedDate, Video


class JsonChannelCache:
    def __init__(self, cache_path: Path) -> None:
        self._cache_path = cache_path

    def read(self) -> Optional[ChannelSnapshot]:
        payload = self._read_raw_payload()
        if payload is None or 'videos' not in payload:
            return None
        videos = self._deserialize_videos(payload['videos'])
        avatar_url = str(payload.get('avatar_url', ''))
        return ChannelSnapshot(videos=videos, avatar_url=avatar_url)

    def write(self, snapshot: ChannelSnapshot, timestamp: float) -> None:
        payload = {
            'timestamp': timestamp,
            'avatar_url': snapshot.avatar_url,
            'videos': [self._serialize_video(video) for video in snapshot.videos],
        }
        self._atomic_write(payload)

    def last_updated_at(self) -> float:
        payload = self._read_raw_payload()
        if payload is None:
            return 0.0
        try:
            return float(payload.get('timestamp', 0.0))
        except (TypeError, ValueError):
            return 0.0

    def mark_attempt(self, timestamp: float) -> None:
        existing = self.read() or ChannelSnapshot()
        self.write(existing, timestamp)

    def _read_raw_payload(self) -> Optional[dict[str, Any]]:
        if not self._cache_path.exists():
            return None
        try:
            data = json.loads(self._cache_path.read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            return None
        return data if isinstance(data, dict) else None

    def _atomic_write(self, payload: dict[str, Any]) -> None:
        self._cache_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self._cache_path.with_suffix(f'{self._cache_path.suffix}.tmp')
        temp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
        os.replace(temp_path, self._cache_path)

    @staticmethod
    def _serialize_video(video: Video) -> dict[str, str]:
        return {
            'video_id': video.video_id,
            'title': video.title,
            'thumbnail_url': video.thumbnail_url,
            'published_at': video.published_at.to_iso8601() if video.published_at else '',
        }

    @staticmethod
    def _deserialize_videos(items: Any) -> tuple[Video, ...]:
        if not isinstance(items, list):
            return ()
        result: list[Video] = []
        for item in items:
            video = JsonChannelCache._deserialize_single_video(item)
            if video is not None:
                result.append(video)
        return tuple(result)

    @staticmethod
    def _deserialize_single_video(item: Any) -> Optional[Video]:
        if not isinstance(item, dict):
            return None
        try:
            return Video(
                video_id=str(item['video_id']),
                title=str(item['title']),
                thumbnail_url=str(item['thumbnail_url']),
                published_at=PublishedDate.try_from_iso8601(str(item.get('published_at', ''))),
            )
        except (KeyError, ValueError):
            return None
