from __future__ import annotations

from typing import Callable, Literal, Optional

from nicegui import ui

from presentation.ui.semantic import SemanticText, decorative_icon

ButtonVariant = Literal['primary', 'secondary', 'accent', 'ghost']

BASE_CLASSES = (
    'rounded-full px-5 py-2.5 text-sm font-semibold '
    'transition-colors duration-200 ease-out cursor-pointer min-h-[40px]'
)

VARIANT_CLASSES: dict[ButtonVariant, str] = {
    'primary': 'bg-slate-900 text-white hover:bg-slate-800 shadow-sm hover:shadow-md',
    'secondary': 'bg-white text-slate-900 border border-slate-200/90 hover:bg-slate-50 hover:border-slate-300 shadow-sm',
    'accent': 'lm-accent-bg text-white shadow-sm hover:shadow-md',
    'ghost': 'text-slate-600 hover:text-slate-900 hover:bg-slate-100/80 px-4 py-2',
}


def _build_classes(variant: ButtonVariant) -> str:
    style = VARIANT_CLASSES.get(variant, VARIANT_CLASSES['primary'])
    return f'{BASE_CLASSES} {style}'


def _render_link(
    text: str,
    href: str,
    classes: str,
    icon: Optional[str],
    aria_label: Optional[str],
) -> ui.link:
    is_external = href.startswith(('http://', 'https://'))
    link_classes = f'{classes} no-underline inline-flex items-center justify-center gap-2'
    with ui.link(target=href, new_tab=is_external).classes(link_classes) as link:
        if is_external:
            link.props['rel'] = 'noopener noreferrer'
        if aria_label:
            link.props['aria-label'] = aria_label
        if icon:
            decorative_icon(icon, 'text-base')
        SemanticText(tag='span', text=text)
    return link


def Button(
    text: str,
    on_click: Optional[Callable] = None,
    variant: ButtonVariant = 'primary',
    icon: Optional[str] = None,
    href: Optional[str] = None,
    aria_label: Optional[str] = None,
):
    classes = _build_classes(variant)
    if href:
        return _render_link(text, href, classes, icon, aria_label)
    button = ui.button(text, on_click=on_click, icon=icon).classes(classes)
    button.props('flat unelevated no-caps')
    if aria_label:
        button.props['aria-label'] = aria_label
    return button
