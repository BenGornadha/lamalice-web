from __future__ import annotations

from typing import Sequence

from nicegui import ui

from domain.portfolio import SectionCopy
from domain.video import Video
from presentation.ui.badge import Badge
from presentation.ui.button import Button
from presentation.ui.card import Card
from presentation.ui.section import Section, SectionHeader
from presentation.ui.semantic import SemanticText, decorative_icon, heading, native_image


def _render_thumbnail(video: Video, is_latest: bool) -> None:
    with ui.element('div').classes('w-full aspect-video overflow-hidden relative bg-slate-900 rounded-t-3xl'):
        native_image(
            src=video.thumbnail_url,
            alt='',
            width=480,
            height=360,
            loading='lazy',
            classes='w-full h-full object-cover zoom-on-hover',
        )
        if is_latest:
            with ui.element('div').classes('absolute top-3 left-3'):
                Badge('★ Dernière sortie', variant='accent')
        with ui.element('div').classes(
            'absolute bottom-3 right-3 w-10 h-10 rounded-full bg-slate-900/80 text-white '
            'backdrop-blur-sm flex items-center justify-center lm-group-accent-bg transition-colors'
        ):
            decorative_icon('play_arrow', 'text-xl')


def _render_video_body(video: Video) -> None:
    with ui.element('div').classes('p-6 flex flex-col gap-3 flex-1 justify-between'):
        with ui.element('div').classes('flex flex-col gap-1.5'):
            if video.formatted_date:
                SemanticText(tag='p', text=video.formatted_date).classes('text-xs font-mono text-slate-400 m-0')
            heading(
                3,
                video.title,
                'text-base font-bold leading-snug text-slate-900 line-clamp-2 '
                'lm-group-accent-text transition-colors m-0',
            )
        link = ui.link('Regarder sur YouTube →', target=video.watch_url, new_tab=True).classes(
            'stretched-link text-xs font-semibold lm-accent-text no-underline mt-1 self-start'
        )
        link.props['rel'] = 'noopener noreferrer'
        link.props['aria-label'] = f'Regarder sur YouTube : {video.title}'


def _render_video_card(video: Video, is_latest: bool) -> None:
    with Card(
        featured=is_latest,
        tag='article',
        extra_classes='group bento-lift flex flex-col justify-between overflow-hidden',
    ):
        _render_thumbnail(video, is_latest)
        _render_video_body(video)


def _render_empty_state(channel_url: str) -> None:
    with Card(extra_classes='p-8 flex flex-col text-center items-center gap-3'):
        heading(3, 'Retrouve toutes mes vidéos sur YouTube', 'text-lg font-bold text-slate-900 m-0')
        Button('Ouvrir la chaîne YouTube', href=channel_url, variant='primary', icon='north_east')


def videos_section(copy: SectionCopy, videos: Sequence[Video], channel_url: str) -> None:
    with Section(section_id='videos'):
        with ui.element('div').classes('w-full flex justify-between items-end flex-wrap gap-4'):
            SectionHeader(copy.eyebrow, copy.title, copy.subtitle)
            Button('Voir toute la chaîne', href=channel_url, variant='secondary', icon='north_east')
        if not videos:
            _render_empty_state(channel_url)
            return
        with ui.element('div').classes('w-full grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6'):
            for index, video in enumerate(videos):
                _render_video_card(video, is_latest=(index == 0))
