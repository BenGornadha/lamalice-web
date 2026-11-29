from __future__ import annotations

from typing import Optional

from nicegui import ui

from presentation.ui.semantic import SemanticText, heading, paragraph


def Section(
    section_id: Optional[str] = None,
    spacing: str = 'py-14 md:py-20',
    extra_classes: str = '',
) -> ui.element:
    wrapper = ui.element('section').classes(f'w-full flex justify-center {extra_classes}'.strip())
    if section_id:
        wrapper.props['id'] = section_id
    with wrapper:
        return ui.element('div').classes(f'w-full max-w-6xl px-6 {spacing} flex flex-col gap-8')


def SectionHeader(eyebrow: Optional[str], title: str, subtitle: str) -> ui.element:
    with ui.element('div').classes('flex flex-col gap-1.5') as container:
        if eyebrow:
            SemanticText(tag='p', text=eyebrow).classes(
                'text-xs font-mono font-semibold uppercase tracking-widest lm-accent-text m-0'
            )
        heading(2, title, 'text-3xl md:text-4xl font-bold tracking-tight text-slate-900 m-0')
        paragraph(subtitle, 'text-base md:text-lg text-slate-500 max-w-2xl leading-relaxed m-0')
    return container
