from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class YouTubeCredentials:
    api_key: str
    channel_id: str

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key.strip() and self.channel_id.strip())
