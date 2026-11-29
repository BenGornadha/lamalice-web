from __future__ import annotations

from nicegui import ui

from domain.portfolio import GameMetric, GameShowcase, StoreBadge
from presentation.ui.badge import Badge
from presentation.ui.button import Button
from presentation.ui.card import Card
from presentation.ui.section import Section
from presentation.ui.semantic import SemanticText, heading, native_image, paragraph


def _render_store_badges(badges: tuple[StoreBadge, ...]) -> None:
    if not badges:
        return
    with ui.element('div').classes('flex flex-wrap items-center gap-3 mt-2'):
        for badge in badges:
            with ui.link(target=badge.url, new_tab=True).classes('inline-flex items-center') as link:
                link.props['rel'] = 'noopener noreferrer'
                native_image(
                    src=badge.image_url,
                    alt=badge.label,
                    width=badge.width,
                    height=badge.height,
                    loading='lazy',
                    classes=f'{badge.css_height} w-auto',
                )


def _render_game_pitch(game: GameShowcase) -> None:
    with ui.element('div').classes('lg:col-span-7 flex flex-col gap-4'):
        with ui.element('div').classes('flex items-center gap-2 flex-wrap'):
            Badge(game.category_badge, variant='neutral')
            Badge(game.availability_badge, variant='success', dot=True)
        heading(2, game.name, 'text-3xl md:text-4xl font-extrabold tracking-tight text-slate-900 m-0')
        paragraph(game.tagline, 'text-lg font-medium lm-accent-text m-0')
        paragraph(game.description, 'text-sm md:text-base text-slate-600 leading-relaxed whitespace-pre-line m-0')
        _render_store_badges(game.store_badges)
        with ui.element('div').classes('pt-1'):
            Button(f'Rejoindre le Discord {game.name}', href=game.discord_url, variant='secondary', icon='forum')


def _render_metric_item(metric: GameMetric) -> None:
    with ui.element('li').classes(
        'rounded-2xl bg-slate-50/90 border border-slate-200/80 p-4 flex flex-col '
        'items-center text-center gap-1 bento-lift'
    ):
        SemanticText(tag='span', text=metric.value).classes('text-2xl font-extrabold lm-accent-text tracking-tight')
        SemanticText(tag='span', text=metric.label).classes('text-xs font-medium text-slate-500')


def _render_stats_bento(game: GameShowcase) -> None:
    with ui.element('div').classes('lg:col-span-5 flex flex-col gap-4'):
        if game.image_url:
            native_image(
                src=game.image_url,
                alt=f'Aperçu du jeu {game.name}',
                loading='lazy',
                classes='w-full rounded-2xl shadow-lg object-cover',
            )
        metrics_list = ui.element('ul').classes('w-full grid grid-cols-2 sm:grid-cols-3 gap-3 list-none m-0 p-0')
        metrics_list.props['role'] = 'list'
        metrics_list.props['aria-label'] = f'Chiffres clés de {game.name}'
        with metrics_list:
            for metric in game.metrics:
                _render_metric_item(metric)
        with ui.element('blockquote').classes('rounded-2xl bg-slate-900 text-white p-5 m-0'):
            SemanticText(tag='p', text='MÉCANIQUE CLÉ').classes('text-xs font-mono text-blue-400 tracking-widest m-0')
            paragraph(game.quote or game.tagline, 'text-sm font-medium leading-relaxed mt-1 mb-0')


def game_section(game: GameShowcase) -> None:
    with Section(section_id='game'):
        with Card(extra_classes='p-7 md:p-10'):
            with ui.element('div').classes('w-full grid grid-cols-1 lg:grid-cols-12 gap-8 items-center'):
                _render_game_pitch(game)
                _render_stats_bento(game)
