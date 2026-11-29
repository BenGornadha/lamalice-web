from __future__ import annotations

from datetime import datetime

from nicegui import ui

from domain.portfolio import CreatorProfile
from presentation.ui.semantic import paragraph


def footer_section(profile: CreatorProfile) -> None:
    year = datetime.now().year
    footer_classes = 'w-full flex justify-center py-8 border-t border-slate-200/80 bg-white/75 backdrop-blur-sm'
    with ui.element('footer').classes(footer_classes):
        with ui.element('div').classes(
            'w-full max-w-6xl px-6 flex items-center justify-between flex-wrap gap-2'
        ):
            paragraph(
                f'© {year} {profile.site_name} ({profile.author_name}). Tous droits réservés.',
                'text-xs text-slate-500 m-0',
            )
            paragraph(profile.footer_signature, 'text-xs font-mono text-slate-500 m-0')
