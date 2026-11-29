from __future__ import annotations

from typing import Sequence

from nicegui import ui

from domain.portfolio import SectionCopy, SocialLink
from presentation.ui.badge import Badge
from presentation.ui.button import Button
from presentation.ui.card import Card
from presentation.ui.section import Section
from presentation.ui.semantic import heading, paragraph


def contact_section(copy: SectionCopy, links: Sequence[SocialLink]) -> None:
    with Section(section_id='contact'):
        with Card(extra_classes='p-8 md:p-12'):
            with ui.element('div').classes('w-full flex flex-col items-center text-center gap-4'):
                Badge(copy.eyebrow, variant='neutral', dot=True)
                heading(2, copy.title, 'text-3xl md:text-4xl font-extrabold tracking-tight text-slate-900 m-0')
                paragraph(copy.subtitle, 'text-base md:text-lg text-slate-500 max-w-xl m-0')
                with ui.element('div').classes('flex gap-3 flex-wrap justify-center pt-2'):
                    for link in links:
                        Button(link.label, href=link.url, variant=link.variant, icon=link.icon)
