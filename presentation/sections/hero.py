from __future__ import annotations

from nicegui import ui

from domain.portfolio import CreatorProfile, EngineeringPillar
from presentation.ui.badge import Badge
from presentation.ui.button import Button
from presentation.ui.card import Card
from presentation.ui.section import Section
from presentation.ui.semantic import SemanticText, heading, native_image, paragraph


def _render_pitch_card(profile: CreatorProfile) -> None:
    with Card(extra_classes='lg:col-span-7 p-8 md:p-10 flex flex-col justify-between gap-8'):
        with ui.element('div').classes('flex flex-col items-start gap-5'):
            Badge(f'{profile.author_name} · {profile.role_title}', variant='neutral', dot=True)
            title = heading(
                1,
                profile.headline,
                'text-4xl md:text-6xl font-extrabold tracking-tight text-slate-900 leading-[1.08] m-0',
            )
            title.props['id'] = 'main-content'
            title.props['tabindex'] = '-1'
            paragraph(profile.bio, 'text-base md:text-lg text-slate-600 leading-relaxed max-w-2xl m-0')
        with ui.element('div').classes('flex flex-wrap items-center gap-3 pt-2'):
            Button('Me contacter sur LinkedIn', href=profile.linkedin_url, variant='primary', icon='north_east')
            Button('Mes vidéos', href='#videos', variant='secondary', icon='play_circle')
            Button('GitHub', href=profile.github_url, variant='ghost', icon='code')


def _render_keywords_list(keywords: tuple[str, ...]) -> None:
    tag_list = ui.element('ul').classes('flex flex-wrap gap-1.5 pt-1 list-none m-0 p-0')
    tag_list.props['role'] = 'list'
    tag_list.props['aria-label'] = 'Principes et domaines clés'
    with tag_list:
        for keyword in keywords:
            with ui.element('li'):
                Badge(keyword, variant='mono')


def _render_profile_tile(profile: CreatorProfile, avatar_url: str) -> None:
    with Card(extra_classes='sm:col-span-2 p-6 md:p-7 flex items-center'):
        with ui.element('div').classes('w-full flex flex-col sm:flex-row items-start sm:items-center gap-5'):
            native_image(
                src=avatar_url,
                alt=f'Photo de profil de {profile.author_name}',
                width=144,
                height=144,
                fetchpriority='high',
                classes=(
                    'w-24 h-24 sm:w-32 sm:h-32 rounded-3xl object-cover '
                    'border-4 border-white shadow-xl ring-1 ring-slate-900/5 shrink-0'
                ),
            )
            with ui.element('div').classes('flex flex-col gap-2 min-w-0'):
                heading(2, profile.handle, 'text-xl font-extrabold text-slate-900 tracking-tight m-0')
                paragraph(profile.profile_summary, 'text-sm text-slate-500 leading-snug m-0')
                _render_keywords_list(profile.keywords)


def _render_pillar_tile(pillar: EngineeringPillar) -> None:
    with Card(extra_classes='p-6 flex flex-col justify-between gap-3 bento-lift'):
        SemanticText(tag='p', text=pillar.index).classes(
            'text-xs font-mono font-semibold lm-accent-text tracking-wider m-0'
        )
        with ui.element('div').classes('flex flex-col gap-1'):
            heading(3, pillar.title, 'text-base font-bold text-slate-900 m-0')
            paragraph(pillar.description, 'text-xs text-slate-500 leading-relaxed m-0')


def hero_section(profile: CreatorProfile, avatar_url: str) -> None:
    with Section(section_id='hero', spacing='pt-10 pb-14 md:pt-14 md:pb-20'):
        with ui.element('div').classes('w-full grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch'):
            _render_pitch_card(profile)
            with ui.element('div').classes('lg:col-span-5 grid grid-cols-1 sm:grid-cols-2 gap-5'):
                _render_profile_tile(profile, avatar_url)
                for pillar in profile.pillars:
                    _render_pillar_tile(pillar)
