from __future__ import annotations

from typing import Literal

from nicegui import ui

from presentation.ui.semantic import SemanticText

BadgeVariant = Literal['neutral', 'accent', 'success', 'mono']

VARIANT_STYLES: dict[BadgeVariant, str] = {
    'neutral': 'bg-slate-100/90 text-slate-700 border border-slate-200/80 font-medium',
    'accent': 'lm-accent-bg text-white border border-transparent font-semibold shadow-sm',
    'success': 'bg-emerald-50 text-emerald-800 border border-emerald-200 font-medium',
    'mono': 'bg-slate-100/80 text-slate-700 border border-slate-200/70 font-mono',
}


def Badge(text: str, variant: BadgeVariant = 'neutral', dot: bool = False) -> ui.element:
    style = VARIANT_STYLES.get(variant, VARIANT_STYLES['neutral'])
    classes = f'inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs {style}'
    with ui.element('span').classes(classes) as badge:
        if dot:
            indicator = ui.element('span').classes('w-2 h-2 rounded-full bg-emerald-500 shrink-0')
            indicator.props['aria-hidden'] = 'true'
        SemanticText(tag='span', text=text)
    return badge
