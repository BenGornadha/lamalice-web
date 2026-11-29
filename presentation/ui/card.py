from __future__ import annotations

from typing import Literal

from nicegui import ui

CardTag = Literal['div', 'article']

BASE_CARD_CLASSES = (
    'relative w-full rounded-3xl bg-white/95 backdrop-blur-sm '
    'shadow-[0_2px_16px_-4px_rgba(15,23,42,0.06)] '
    'hover:shadow-[0_16px_36px_-8px_rgba(15,23,42,0.10)] '
    'transition-shadow duration-300'
)


def Card(featured: bool = False, extra_classes: str = '', tag: CardTag = 'div') -> ui.element:
    border = 'lm-featured-card' if featured else 'border border-slate-200/80'
    return ui.element(tag).classes(f'{BASE_CARD_CLASSES} {border} {extra_classes}'.strip())
