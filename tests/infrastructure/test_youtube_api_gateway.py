from __future__ import annotations

from typing import Any
import httpx
import pytest

from infrastructure.youtube.credentials import YouTubeCredentials
from infrastructure.youtube.youtube_api_gateway import YouTubeApiGateway


class FakeHttpResponse:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, Any]:
        return self._payload


class FakeHttpRecorder:
    def __init__(self, responses: list[FakeHttpResponse]) -> None:
        self._responses = list(responses)
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def __call__(self, url: str, *, params: dict[str, Any], timeout: float) -> FakeHttpResponse:
        self.calls.append((url, params))
        return self._responses.pop(0)


def _search_item(video_id: str, title: str, channel_id: str = 'chan-1', width: int = 1280, height: int = 720) -> dict[str, Any]:
    return {
        'id': {'videoId': video_id},
        'snippet': {
            'channelId': channel_id,
            'title': title,
            'publishedAt': '2026-08-01T08:00:29Z',
            'thumbnails': {'high': {'url': f'https://img.example/{video_id}.jpg', 'width': width, 'height': height}},
        },
    }


class TestYouTubeApiGateway:
    def test_raises_when_credentials_missing(self) -> None:
        gateway = YouTubeApiGateway(YouTubeCredentials(api_key='', channel_id=''))
        with pytest.raises(RuntimeError, match='configured'):
            gateway.fetch_channel_snapshot(max_videos=3)

    def test_batches_video_details_and_filters_shorts_verticals_and_other_channels(self) -> None:
        search_payload = {
            'items': [
                _search_item('long-1', 'Clean Code &amp; SOLID'),
                _search_item('hour-1', 'Architecture 1h'),
                _search_item('short-1', 'Un short'),
                _search_item('vert-1', 'Verticale', width=720, height=1280),
                _search_item('other-1', 'Autre chaîne', channel_id='foreign'),
            ]
        }
        details_payload = {
            'items': [
                {'id': 'long-1', 'contentDetails': {'duration': 'PT10M15S'}},
                {'id': 'hour-1', 'contentDetails': {'duration': 'PT1H5M0S'}},
                {'id': 'short-1', 'contentDetails': {'duration': 'PT45S'}},
                {'id': 'vert-1', 'contentDetails': {'duration': 'PT12M0S'}},
            ]
        }
        channel_payload = {
            'items': [{'snippet': {'thumbnails': {'high': {'url': 'https://img.example/avatar.jpg'}}}}]
        }
        http = FakeHttpRecorder([
            FakeHttpResponse(search_payload),
            FakeHttpResponse(details_payload),
            FakeHttpResponse(channel_payload),
        ])
        gateway = YouTubeApiGateway(YouTubeCredentials('key', 'chan-1'), http_get=http)

        snapshot = gateway.fetch_channel_snapshot(max_videos=5)

        assert len(http.calls) == 3
        assert http.calls[1][1]['id'] == 'long-1,hour-1,short-1,vert-1'
        assert [v.video_id for v in snapshot.videos] == ['long-1', 'hour-1']
        assert snapshot.videos[0].title == 'Clean Code & SOLID'
        assert snapshot.avatar_url == 'https://img.example/avatar.jpg'

    def test_respects_max_videos_limit(self) -> None:
        search_payload = {'items': [_search_item('v1', 'Un'), _search_item('v2', 'Deux')]}
        details_payload = {
            'items': [
                {'id': 'v1', 'contentDetails': {'duration': 'PT8M0S'}},
                {'id': 'v2', 'contentDetails': {'duration': 'PT9M0S'}},
            ]
        }
        channel_payload = {'items': []}
        http = FakeHttpRecorder([
            FakeHttpResponse(search_payload),
            FakeHttpResponse(details_payload),
            FakeHttpResponse(channel_payload),
        ])
        gateway = YouTubeApiGateway(YouTubeCredentials('key', 'chan-1'), http_get=http)

        snapshot = gateway.fetch_channel_snapshot(max_videos=1)

        assert [v.video_id for v in snapshot.videos] == ['v1']
        assert snapshot.avatar_url == ''

    def test_http_errors_never_leak_api_key_in_exception_message(self) -> None:
        secret_key = 'SUPER_SECRET_API_KEY_12345'

        def failing_http(url: str, *, params: dict[str, Any], timeout: float) -> Any:
            request = httpx.Request('GET', url, params=params)
            response = httpx.Response(400, request=request)
            response.raise_for_status()

        gateway = YouTubeApiGateway(YouTubeCredentials(secret_key, 'chan-1'), http_get=failing_http)

        with pytest.raises(RuntimeError) as exc_info:
            gateway.fetch_channel_snapshot(max_videos=3)

        assert 'HTTP 400' in str(exc_info.value)
        assert secret_key not in str(exc_info.value)
