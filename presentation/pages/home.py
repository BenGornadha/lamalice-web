from __future__ import annotations

from nicegui import ui

from application.dto import PortfolioView
from presentation.sections.contact import contact_section
from presentation.sections.footer import footer_section
from presentation.sections.game import game_section
from presentation.sections.header import header_section
from presentation.sections.hero import hero_section
from presentation.sections.prompts import prompts_section
from presentation.sections.videos import videos_section
from presentation.theme.global_theme import apply_global_theme
from presentation.theme.palette import ColorPalette, DEFAULT_PALETTE


def render_home_page(view: PortfolioView, palette: ColorPalette = DEFAULT_PALETTE) -> None:
    content = view.content
    apply_global_theme(
        palette=palette,
        title=content.page_title,
        description=content.meta_description,
    )
    header_section(content.profile, content.navigation)
    with ui.element('div').classes('w-full min-h-screen flex flex-col justify-between'):
        with ui.element('div').classes('w-full flex flex-col'):
            hero_section(content.profile, view.avatar_url)
            videos_section(content.videos_copy, view.latest_videos, content.profile.youtube_url)
            prompts_section(content.prompts_copy, content.prompts)
            game_section(content.game)
            contact_section(content.contact_copy, content.contact_links)
        footer_section(content.profile)
