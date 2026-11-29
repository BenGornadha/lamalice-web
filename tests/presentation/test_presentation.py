from __future__ import annotations

from nicegui import ui

from application.dto import PortfolioView
from domain.portfolio import (
    CreatorProfile,
    EngineeringPillar,
    GameMetric,
    GameShowcase,
    NavigationItem,
    PortfolioContent,
    SectionCopy,
    SocialLink,
    StoreBadge,
    SystemPrompt,
)
from domain.video import PublishedDate, Video
from presentation.pages.home import render_home_page
from presentation.sections.contact import contact_section
from presentation.sections.footer import footer_section
from presentation.sections.game import game_section
from presentation.sections.header import header_section
from presentation.sections.hero import hero_section
from presentation.sections.prompts import prompts_section
from presentation.sections.videos import videos_section
from presentation.theme.global_theme import build_head_html
from presentation.theme.palette import DEFAULT_PALETTE
from presentation.ui.badge import Badge
from presentation.ui.button import Button
from presentation.ui.card import Card
from presentation.ui.section import Section, SectionHeader
from presentation.ui.semantic import heading, native_image


def _sample_content() -> PortfolioContent:
    return PortfolioContent(
        page_title='LaMaliceCode — Clean Code & SOLID',
        meta_description='Clean Code, SOLID, SRP et architecture logicielle.',
        profile=CreatorProfile(
            site_name='LaMaliceCode',
            author_name='Benjamin Gornadha',
            handle='@LaMaliceCode',
            role_title='Software Engineer & Content Creator',
            brand_motto='Clean Code · SOLID · Architecture',
            headline='Du code propre, testé et pensé pour durer.',
            bio='Passionné par le Clean Code et SOLID.',
            profile_summary='Créateur Tech YouTube & artisan du code maintenable.',
            email='lamalicecode@gmail.com',
            default_avatar_url='https://example.com/avatar.jpg',
            keywords=('Clean Code', 'SOLID', 'SRP', 'Code Maintenable'),
            pillars=(
                EngineeringPillar('01 / PHILOSOPHIE', 'SOLID & SRP', 'Une classe, une responsabilité.'),
                EngineeringPillar('02 / MÉTHODE', 'Clean Architecture & TDD', 'Domaine isolé et tests unitaires.'),
            ),
            youtube_url='https://youtube.com/@LaMaliceCode',
            linkedin_url='https://linkedin.com/in/test',
            github_url='https://github.com/BenGornadha',
            footer_signature='Clean Code · SOLID · Clean Architecture',
        ),
        navigation=(
            NavigationItem('À propos', 'hero'),
            NavigationItem('Vidéos', 'videos'),
            NavigationItem('Contact', 'contact', is_primary=True),
        ),
        videos_copy=SectionCopy('YouTube', 'Dernières Vidéos', 'Tutoriels Clean Code.'),
        prompts_copy=SectionCopy('IA', 'Mes Prompts Système', 'Mes instructions IA.'),
        prompts=(
            SystemPrompt('Clean Code & TDD', 'FR', 'fr', 'SRP et TDD', ('SRP', 'TDD'), 'Contenu français'),
            SystemPrompt('Clean Architecture', 'EN', 'en', 'Dependency Rule', ('DDD', 'SOLID'), 'English content'),
        ),
        game=GameShowcase(
            name='Hero Line TD',
            category_badge='Side Project',
            availability_badge='Gratuit sur Android & iOS',
            tagline='Line Tower Wars, version mobile.',
            quote='Un pari sur le revenu.',
            description='Construis ton labyrinthe.',
            discord_url='https://discord.gg/test',
            store_badges=(
                StoreBadge('Google Play', 'https://play.google.com', 'https://example.com/gp.png', 165, 64, 'h-[64px]'),
            ),
            metrics=(GameMetric('10', 'Héros jouables'),),
        ),
        contact_copy=SectionCopy('Contact', 'Restons en contact', 'Écris-moi.'),
        contact_links=(
            SocialLink('lamalicecode@gmail.com', 'mailto:lamalicecode@gmail.com', 'mail', 'primary'),
            SocialLink('GitHub', 'https://github.com/BenGornadha', 'code', 'secondary'),
        ),
    )


def _sample_videos() -> tuple[Video, ...]:
    return (
        Video(
            video_id='nFhj-jDsG_s',
            title='Mes 7 conseils pour faire du "Clean Vibe Code"',
            thumbnail_url='https://example.com/thumb-1.jpg',
            published_at=PublishedDate.from_iso8601('2026-08-01T08:00:29Z'),
        ),
        Video(
            video_id='abc123',
            title='SOLID en pratique',
            thumbnail_url='https://example.com/thumb-2.jpg',
            published_at=PublishedDate.from_iso8601('2026-03-02T16:08:54Z'),
        ),
    )


class TestGlobalTheme:
    def test_head_html_includes_metadata_language_and_motion_guards(self) -> None:
        html_str = build_head_html(
            palette=DEFAULT_PALETTE,
            title='LaMaliceCode — Clean Code',
            description='Clean Code & SOLID',
        )

        assert 'name="description"' in html_str
        assert 'property="og:title"' in html_str
        assert "document.documentElement.lang = 'fr'" in html_str
        assert '@media (prefers-reduced-motion: no-preference)' in html_str
        assert '.visually-hidden:where(:not(:focus-within, :active))' in html_str
        assert ':focus-visible' in html_str


class TestUiPrimitives:
    def test_semantic_heading_uses_native_tag(self) -> None:
        h1 = heading(1, 'Titre principal')
        assert h1.tag == 'h1'
        assert h1.text == 'Titre principal'

    def test_native_image_sets_accessibility_and_priority_attributes(self) -> None:
        lcp_img = native_image(
            src='https://example.com/avatar.jpg',
            alt='Avatar',
            width=144,
            height=144,
            fetchpriority='high',
        )
        assert lcp_img.tag == 'img'
        assert lcp_img.props['alt'] == 'Avatar'
        assert lcp_img.props['fetchpriority'] == 'high'
        assert lcp_img.props['referrerpolicy'] == 'no-referrer'
        assert 'loading' not in lcp_img.props

        lazy_img = native_image(
            src='https://example.com/thumb.jpg',
            alt='',
            width=480,
            height=360,
            loading='lazy',
        )
        assert lazy_img.props['loading'] == 'lazy'
        assert 'fetchpriority' not in lazy_img.props

    def test_button_sets_external_rel_and_safe_aria_label(self) -> None:
        link = Button(
            'Regarder',
            href='https://example.com',
            variant='primary',
            icon='north_east',
            aria_label='Regarder "Clean Vibe Code"',
        )
        assert link.props['rel'] == 'noopener noreferrer'
        assert link.props['aria-label'] == 'Regarder "Clean Vibe Code"'

    def test_badge_card_and_section_render_cleanly(self) -> None:
        Badge('Clean Code', variant='neutral', dot=True)
        article = Card(featured=True, tag='article')
        assert article.tag == 'article'
        with Section(section_id='demo'):
            SectionHeader('Eyebrow', 'Titre', 'Sous-titre')


class TestSectionsAndHomePage:
    def test_all_sections_render_with_typed_domain_models(self) -> None:
        content = _sample_content()
        videos = _sample_videos()
        header_section(content.profile, content.navigation)
        with ui.column():
            hero_section(content.profile, avatar_url='https://example.com/live.jpg')
            videos_section(content.videos_copy, videos, channel_url=content.profile.youtube_url)
            videos_section(content.videos_copy, (), channel_url=content.profile.youtube_url)
            prompts_section(content.prompts_copy, content.prompts)
            game_section(content.game)
            contact_section(content.contact_copy, content.contact_links)
            footer_section(content.profile)

    def test_home_page_renders_full_portfolio_view(self) -> None:
        view = PortfolioView(
            content=_sample_content(),
            avatar_url='https://example.com/live.jpg',
            latest_videos=_sample_videos(),
        )
        render_home_page(view, DEFAULT_PALETTE)
