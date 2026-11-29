from __future__ import annotations

import html
import logging
from typing import Any, Callable, Optional

import httpx

from domain.video import ChannelSnapshot, PublishedDate, Video, VideoDuration
from infrastructure.youtube.credentials import YouTubeCredentials

logger = logging.getLogger(__name__)

YOUTUBE_SEARCH_URL = 'https://www.googleapis.com/youtube/v3/search'
YOUTUBE_VIDEOS_URL = 'https://www.googleapis.com/youtube/v3/videos'
YOUTUBE_CHANNELS_URL = 'https://www.googleapis.com/youtube/v3/channels'
SEARCH_FETCH_BATCH_SIZE = 20


class YouTubeApiGateway:
    def __init__(
        self,
        credentials: YouTubeCredentials,
        http_get: Callable[..., Any] = httpx.get,
        timeout_seconds: float = 10.0,
        min_video_seconds: int = 180,
    ) -> None:
        self._credentials = credentials
        self._http_get = http_get
        self._timeout = timeout_seconds
        self._min_video_seconds = min_video_seconds

    def fetch_channel_snapshot(self, max_videos: int) -> ChannelSnapshot:
        if not self._credentials.is_configured:
            raise RuntimeError('YouTube credentials are not configured')
        search_items = self._fetch_search_items()
        durations = self._fetch_durations_by_id(search_items)
        videos = self._select_long_form_videos(search_items, durations, max_videos)
        avatar_url = self._fetch_channel_avatar_safely()
        return ChannelSnapshot(videos=videos, avatar_url=avatar_url)

    def _fetch_search_items(self) -> list[dict[str, Any]]:
        params = {
            'key': self._credentials.api_key,
            'channelId': self._credentials.channel_id,
            'part': 'snippet',
            'order': 'date',
            'maxResults': SEARCH_FETCH_BATCH_SIZE,
            'type': 'video',
        }
        payload = self._get_json(YOUTUBE_SEARCH_URL, params)
        return [
            item for item in payload.get('items', [])
            if item.get('snippet', {}).get('channelId') == self._credentials.channel_id
        ]

    def _fetch_durations_by_id(self, search_items: list[dict[str, Any]]) -> dict[str, VideoDuration]:
        video_ids = [item['id']['videoId'] for item in search_items if item.get('id', {}).get('videoId')]
        if not video_ids:
            return {}
        params = {
            'key': self._credentials.api_key,
            'id': ','.join(video_ids),
            'part': 'contentDetails',
        }
        payload = self._get_json(YOUTUBE_VIDEOS_URL, params)
        return self._parse_durations(payload.get('items', []))

    def _select_long_form_videos(
        self,
        items: list[dict[str, Any]],
        durations: dict[str, VideoDuration],
        max_videos: int,
    ) -> tuple[Video, ...]:
        selected: list[Video] = []
        for item in items:
            video = self._to_long_form_video(item, durations)
            if video is not None:
                selected.append(video)
            if len(selected) >= max_videos:
                break
        return tuple(selected)

    def _to_long_form_video(
        self,
        item: dict[str, Any],
        durations: dict[str, VideoDuration],
    ) -> Optional[Video]:
        video_id = item.get('id', {}).get('videoId', '')
        duration = durations.get(video_id)
        if duration is None or duration.is_short(self._min_video_seconds):
            return None
        thumbnail = self._extract_landscape_thumbnail(item)
        if not thumbnail:
            return None
        snippet = item['snippet']
        return Video(
            video_id=video_id,
            title=html.unescape(snippet['title']),
            thumbnail_url=thumbnail,
            published_at=PublishedDate.try_from_iso8601(snippet.get('publishedAt', '')),
        )

    def _fetch_channel_avatar_safely(self) -> str:
        params = {
            'key': self._credentials.api_key,
            'id': self._credentials.channel_id,
            'part': 'snippet',
        }
        try:
            payload = self._get_json(YOUTUBE_CHANNELS_URL, params)
        except Exception as exc:
            logger.warning('Failed to fetch YouTube channel avatar: %s', exc)
            return ''
        return self._extract_avatar_url(payload)

    def _get_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        try:
            response = self._http_get(url, params=params, timeout=self._timeout)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            raise RuntimeError(f'YouTube API returned HTTP {status} for {url}') from None
        except httpx.HTTPError as exc:
            raise RuntimeError(f'YouTube API transport error for {url}: {exc.__class__.__name__}') from None

    @staticmethod
    def _parse_durations(items: list[dict[str, Any]]) -> dict[str, VideoDuration]:
        parsed: dict[str, VideoDuration] = {}
        for item in items:
            video_id = item.get('id', '')
            raw_duration = item.get('contentDetails', {}).get('duration', '')
            try:
                parsed[video_id] = VideoDuration.from_iso8601(raw_duration)
            except ValueError:
                continue
        return parsed

    @staticmethod
    def _extract_landscape_thumbnail(item: dict[str, Any]) -> str:
        thumb = item.get('snippet', {}).get('thumbnails', {}).get('high', {})
        width = int(thumb.get('width', 0) or 0)
        height = int(thumb.get('height', 0) or 0)
        if height > width:
            return ''
        return str(thumb.get('url', ''))

    @staticmethod
    def _extract_avatar_url(payload: dict[str, Any]) -> str:
        items = payload.get('items', [])
        if not items:
            return ''
        thumbs = items[0].get('snippet', {}).get('thumbnails', {})
        return str(thumbs.get('high', thumbs.get('default', {})).get('url', ''))
