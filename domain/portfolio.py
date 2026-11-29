from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from domain.validation import require_email, require_http_url, require_non_empty, require_safe_link

LinkVariant = Literal['primary', 'secondary', 'accent', 'ghost']
PromptLanguage = Literal['fr', 'en']


@dataclass(frozen=True)
class NavigationItem:
    label: str
    anchor_id: str
    is_primary: bool = False

    def __post_init__(self) -> None:
        require_non_empty(self.label, 'label')
        require_non_empty(self.anchor_id, 'anchor_id')

    @property
    def href(self) -> str:
        return f'#{self.anchor_id}'


@dataclass(frozen=True)
class SocialLink:
    label: str
    url: str
    icon: str
    variant: LinkVariant = 'secondary'

    def __post_init__(self) -> None:
        require_non_empty(self.label, 'label')
        require_safe_link(self.url, 'url')
        require_non_empty(self.icon, 'icon')

    @property
    def is_external(self) -> bool:
        return self.url.startswith(('http://', 'https://'))


@dataclass(frozen=True)
class EngineeringPillar:
    index: str
    title: str
    description: str

    def __post_init__(self) -> None:
        require_non_empty(self.index, 'index')
        require_non_empty(self.title, 'title')
        require_non_empty(self.description, 'description')


@dataclass(frozen=True)
class CreatorProfile:
    site_name: str
    author_name: str
    handle: str
    role_title: str
    brand_motto: str
    headline: str
    bio: str
    profile_summary: str
    email: str
    default_avatar_url: str
    keywords: tuple[str, ...]
    pillars: tuple[EngineeringPillar, ...]
    youtube_url: str
    linkedin_url: str
    github_url: str
    footer_signature: str

    def __post_init__(self) -> None:
        require_non_empty(self.site_name, 'site_name')
        require_non_empty(self.author_name, 'author_name')
        require_non_empty(self.headline, 'headline')
        require_email(self.email, 'email')
        require_http_url(self.default_avatar_url, 'default_avatar_url')
        require_http_url(self.youtube_url, 'youtube_url')
        require_http_url(self.linkedin_url, 'linkedin_url')
        require_http_url(self.github_url, 'github_url')
        if not self.keywords:
            raise ValueError('keywords must not be empty')
        if not self.pillars:
            raise ValueError('pillars must not be empty')


@dataclass(frozen=True)
class SystemPrompt:
    title: str
    badge: str
    language: PromptLanguage
    description: str
    tags: tuple[str, ...]
    content: str

    def __post_init__(self) -> None:
        require_non_empty(self.title, 'title')
        require_non_empty(self.badge, 'badge')
        require_non_empty(self.description, 'description')
        require_non_empty(self.content, 'content')


@dataclass(frozen=True)
class StoreBadge:
    label: str
    url: str
    image_url: str
    width: int
    height: int
    css_height: str

    def __post_init__(self) -> None:
        require_non_empty(self.label, 'label')
        require_http_url(self.url, 'url')
        require_http_url(self.image_url, 'image_url')
        if self.width <= 0 or self.height <= 0:
            raise ValueError('Store badge dimensions must be positive')


@dataclass(frozen=True)
class GameMetric:
    value: str
    label: str

    def __post_init__(self) -> None:
        require_non_empty(self.value, 'value')
        require_non_empty(self.label, 'label')


@dataclass(frozen=True)
class GameShowcase:
    name: str
    category_badge: str
    availability_badge: str
    tagline: str
    quote: str
    description: str
    discord_url: str
    image_url: str = ''
    store_badges: tuple[StoreBadge, ...] = ()
    metrics: tuple[GameMetric, ...] = ()

    def __post_init__(self) -> None:
        require_non_empty(self.name, 'name')
        require_non_empty(self.tagline, 'tagline')
        require_non_empty(self.description, 'description')
        require_http_url(self.discord_url, 'discord_url')
        if self.image_url:
            require_http_url(self.image_url, 'image_url')


@dataclass(frozen=True)
class SectionCopy:
    eyebrow: str
    title: str
    subtitle: str

    def __post_init__(self) -> None:
        require_non_empty(self.eyebrow, 'eyebrow')
        require_non_empty(self.title, 'title')
        require_non_empty(self.subtitle, 'subtitle')


@dataclass(frozen=True)
class PortfolioContent:
    page_title: str
    meta_description: str
    profile: CreatorProfile
    navigation: tuple[NavigationItem, ...]
    videos_copy: SectionCopy
    prompts_copy: SectionCopy
    prompts: tuple[SystemPrompt, ...]
    game: GameShowcase
    contact_copy: SectionCopy
    contact_links: tuple[SocialLink, ...]
