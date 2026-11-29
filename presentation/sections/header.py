from __future__ import annotations

from typing import Sequence

from nicegui import ui

from domain.portfolio import CreatorProfile, NavigationItem
from presentation.ui.badge import Badge
from presentation.ui.button import Button
from presentation.ui.semantic import SemanticText, decorative_icon

NAV_MENU_ID = 'site-nav-menu'


def _render_skip_link() -> None:
    skip = ui.link('Aller au contenu principal', target='#main-content').classes(
        'skip-link visually-hidden'
    )
    skip.props['target'] = '_self'


def _render_brand(profile: CreatorProfile) -> None:
    with ui.link(target='#hero').classes('inline-flex items-center gap-3 no-underline text-slate-900') as brand:
        brand.props['aria-label'] = f'{profile.site_name} — Retour en haut de page'
        with ui.element('span').classes(
            'w-9 h-9 rounded-xl bg-slate-900 text-white font-bold text-xs '
            'flex items-center justify-center shadow-sm shrink-0'
        ) as monogram:
            monogram.props['aria-hidden'] = 'true'
            SemanticText(tag='span', text='LM')
        SemanticText(tag='span', text=profile.site_name).classes('text-lg font-bold tracking-tight text-slate-900')
    with ui.element('div').classes('lm-desktop-only'):
        Badge(profile.brand_motto, variant='neutral', dot=True)


def _render_menu_trigger() -> None:
    button = ui.element('button').classes(
        'lm-menu-button inline-flex items-center gap-1.5 rounded-full px-3.5 py-2 text-sm font-semibold '
        'text-slate-800 bg-white border border-slate-200/90 hover:bg-slate-50 shadow-sm cursor-pointer min-h-[40px]'
    )
    button.props['type'] = 'button'
    button.props['popovertarget'] = NAV_MENU_ID
    button.props['popovertargetaction'] = 'toggle'
    button.props['aria-controls'] = NAV_MENU_ID
    with button:
        decorative_icon('menu', 'text-lg')
        SemanticText(tag='span', text='Menu')


def _render_navigation(items: Sequence[NavigationItem]) -> None:
    nav = ui.element('nav')
    nav.props['aria-label'] = 'Principale'
    with nav:
        _render_menu_trigger()
        menu = ui.element('ul').classes('lm-site-menu')
        menu.props['id'] = NAV_MENU_ID
        menu.props['popover'] = 'auto'
        with menu:
            for item in items:
                variant = 'primary' if item.is_primary else 'ghost'
                with ui.element('li'):
                    Button(item.label, href=item.href, variant=variant)


def header_section(profile: CreatorProfile, navigation: Sequence[NavigationItem]) -> None:
    header_classes = (
        'lm-site-header w-full !bg-white/85 backdrop-blur-md '
        'border-b border-slate-200/80 text-slate-900 p-0 z-50'
    )
    with ui.header(elevated=False).classes(header_classes):
        _render_skip_link()
        with ui.element('div').classes(
            'lm-header-inner w-full max-w-6xl mx-auto flex items-center justify-between gap-4 py-3 px-6'
        ):
            with ui.element('div').classes('flex items-center gap-3'):
                _render_brand(profile)
            _render_navigation(navigation)
