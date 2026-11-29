import pytest

from domain.portfolio import (
    CreatorProfile,
    EngineeringPillar,
    GameMetric,
    GameShowcase,
    NavigationItem,
    SocialLink,
    StoreBadge,
    SystemPrompt,
)


class TestCreatorProfile:
    def test_rejects_empty_keywords(self) -> None:
        with pytest.raises(ValueError):
            CreatorProfile(
                site_name='LaMaliceCode',
                author_name='Benjamin',
                handle='@LaMaliceCode',
                role_title='Software Engineer',
                brand_motto='Clean Code',
                headline='Du code propre',
                bio='Bio',
                profile_summary='Summary',
                email='test@example.com',
                default_avatar_url='https://example.com/a.jpg',
                keywords=(),
                pillars=(EngineeringPillar('01', 'SRP', 'Desc'),),
                youtube_url='https://youtube.com',
                linkedin_url='https://linkedin.com',
                github_url='https://github.com',
                footer_signature='Clean Code',
            )

    def test_rejects_invalid_email(self) -> None:
        with pytest.raises(ValueError):
            CreatorProfile(
                site_name='LaMaliceCode',
                author_name='Benjamin',
                handle='@LaMaliceCode',
                role_title='Software Engineer',
                brand_motto='Clean Code',
                headline='Du code propre',
                bio='Bio',
                profile_summary='Summary',
                email='not-an-email',
                default_avatar_url='https://example.com/a.jpg',
                keywords=('Clean Code',),
                pillars=(EngineeringPillar('01', 'SRP', 'Desc'),),
                youtube_url='https://youtube.com',
                linkedin_url='https://linkedin.com',
                github_url='https://github.com',
                footer_signature='Clean Code',
            )


class TestSystemPrompt:
    def test_rejects_blank_content(self) -> None:
        with pytest.raises(ValueError):
            SystemPrompt(
                title='Clean Code',
                badge='FR',
                language='fr',
                description='Description',
                tags=('SRP',),
                content='   ',
            )


class TestNavigationAndLinks:
    def test_navigation_item_builds_anchor_href(self) -> None:
        item = NavigationItem(label='Vidéos', anchor_id='videos')
        assert item.href == '#videos'

    def test_navigation_item_rejects_blank_anchor(self) -> None:
        with pytest.raises(ValueError):
            NavigationItem(label='Vidéos', anchor_id='')

    def test_social_link_detects_external_urls(self) -> None:
        external = SocialLink(label='GitHub', url='https://github.com/BenGornadha', icon='code')
        mailto = SocialLink(label='Email', url='mailto:test@example.com', icon='mail')
        assert external.is_external is True
        assert mailto.is_external is False

    def test_social_link_rejects_unsafe_scheme(self) -> None:
        with pytest.raises(ValueError):
            SocialLink(label='Bad', url='javascript:alert(1)', icon='code')


class TestGameShowcase:
    def test_store_badge_requires_positive_dimensions(self) -> None:
        with pytest.raises(ValueError):
            StoreBadge(
                label='Google Play',
                url='https://play.google.com',
                image_url='https://example.com/badge.png',
                width=0,
                height=44,
                css_height='h-[44px]',
            )

    def test_game_showcase_validates_name_and_metrics(self) -> None:
        game = GameShowcase(
            name='Hero Line TD',
            category_badge='Side Project',
            availability_badge='Gratuit',
            tagline='Line Tower Wars',
            quote='Un pari',
            description='Description',
            discord_url='https://discord.gg/test',
            metrics=(GameMetric(value='10', label='Héros'),),
        )
        assert game.name == 'Hero Line TD'
        assert len(game.metrics) == 1
