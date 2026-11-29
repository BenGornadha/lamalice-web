from __future__ import annotations

from typing import Literal, Optional

from nicegui import ui
from nicegui.elements.mixins.text_element import TextElement

HeadingLevel = Literal[1, 2, 3, 4]
ImageLoading = Literal['lazy', 'eager']
FetchPriority = Literal['high', 'low']


class SemanticText(TextElement):
    def __init__(self, tag: str, text: str = '') -> None:
        super().__init__(tag=tag, text=text)


def heading(level: HeadingLevel, text: str, classes: str = '') -> SemanticText:
    element = SemanticText(tag=f'h{level}', text=text)
    if classes:
        element.classes(classes)
    return element


def paragraph(text: str, classes: str = '') -> SemanticText:
    element = SemanticText(tag='p', text=text)
    if classes:
        element.classes(classes)
    return element


def decorative_icon(name: str, classes: str = 'text-base') -> ui.icon:
    icon = ui.icon(name).classes(classes)
    icon.props['aria-hidden'] = 'true'
    return icon


def native_image(
    src: str,
    alt: str,
    classes: str = '',
    width: Optional[int] = None,
    height: Optional[int] = None,
    loading: Optional[ImageLoading] = None,
    fetchpriority: Optional[FetchPriority] = None,
) -> ui.element:
    img = ui.element('img')
    is_external = src.startswith(('http://', 'https://'))
    attrs = {
        'src': src,
        'alt': alt,
        'width': str(width) if width is not None else None,
        'height': str(height) if height is not None else None,
        'loading': loading,
        'fetchpriority': fetchpriority,
        'referrerpolicy': 'no-referrer' if is_external else None,
    }
    for key, value in attrs.items():
        if value is not None:
            img.props[key] = value
    return img.classes(classes) if classes else img


def scrollable_code_block(
    content: str,
    label: str,
    lang: str = 'fr',
    max_height_classes: str = 'max-h-52',
) -> ui.element:
    pre = ui.element('pre').classes(
        f'w-full {max_height_classes} overflow-y-auto rounded-2xl bg-slate-50/90 '
        'p-4 border border-slate-200/80 m-0'
    )
    pre.props['role'] = 'region'
    pre.props['aria-label'] = label
    pre.props['tabindex'] = '0'
    pre.props['lang'] = lang
    with pre:
        SemanticText(tag='code', text=content).classes(
            'block text-xs font-mono text-slate-700 whitespace-pre-wrap leading-relaxed'
        )
    return pre
