from __future__ import annotations

from typing import Sequence

from nicegui import ui

from domain.portfolio import SectionCopy, SystemPrompt
from presentation.ui.badge import Badge
from presentation.ui.button import Button
from presentation.ui.card import Card
from presentation.ui.section import Section, SectionHeader
from presentation.ui.semantic import heading, paragraph, scrollable_code_block


def _copy_prompt(content: str) -> None:
    ui.clipboard.write(content)
    ui.notify('Prompt copié dans le presse-papier !', type='positive')


def _render_dialog_header(prompt: SystemPrompt, dialog: ui.dialog) -> None:
    with ui.element('div').classes('w-full flex items-start justify-between gap-4'):
        with ui.element('div').classes('flex flex-col gap-1'):
            heading(3, prompt.title, 'text-xl font-bold text-slate-900 m-0')
            paragraph(prompt.description, 'text-xs text-slate-500 m-0')
        close_btn = ui.button(icon='close', on_click=dialog.close).props('flat round dense')
        close_btn.props['aria-label'] = f'Fermer la fenêtre {prompt.title}'


def _build_prompt_dialog(prompt: SystemPrompt) -> ui.dialog:
    with ui.dialog() as dialog, Card(extra_classes='max-w-2xl w-full p-6 md:p-8 flex flex-col gap-4'):
        _render_dialog_header(prompt, dialog)
        scrollable_code_block(
            content=prompt.content,
            label=f'Contenu complet du prompt {prompt.title}',
            lang=prompt.language,
            max_height_classes='max-h-96',
        )
        with ui.element('div').classes('w-full flex justify-end gap-2 pt-2'):
            Button('Fermer', on_click=dialog.close, variant='ghost')
            Button(
                'Copier le prompt',
                on_click=lambda content=prompt.content: _copy_prompt(content),
                variant='primary',
                icon='content_copy',
            )
    return dialog


def _render_prompt_tags(tags: tuple[str, ...]) -> None:
    if not tags:
        return
    tag_list = ui.element('ul').classes('w-full flex gap-1.5 flex-wrap list-none m-0 p-0')
    tag_list.props['role'] = 'list'
    with tag_list:
        for tag in tags:
            with ui.element('li'):
                Badge(tag, variant='mono')


def _render_prompt_actions(prompt: SystemPrompt, dialog: ui.dialog) -> None:
    with ui.element('div').classes(
        'w-full flex items-center justify-between gap-2 pt-3 border-t border-slate-100 flex-wrap'
    ):
        Button(
            'Lire en plein écran',
            on_click=dialog.open,
            variant='ghost',
            icon='open_in_full',
            aria_label=f'Lire en plein écran : {prompt.title}',
        )
        Button(
            'Copier',
            on_click=lambda content=prompt.content: _copy_prompt(content),
            variant='primary',
            icon='content_copy',
            aria_label=f'Copier : {prompt.title}',
        )


def _render_prompt_card(prompt: SystemPrompt) -> None:
    dialog = _build_prompt_dialog(prompt)
    with Card(tag='article', extra_classes='p-6 md:p-7 flex flex-col justify-between gap-5 bento-lift'):
        with ui.element('div').classes('w-full flex flex-col gap-3'):
            with ui.element('div').classes('w-full flex items-start justify-between gap-2 flex-wrap'):
                heading(3, prompt.title, 'text-lg font-bold text-slate-900 m-0')
                Badge(prompt.badge, variant='neutral')
            paragraph(prompt.description, 'text-sm text-slate-500 m-0')
            _render_prompt_tags(prompt.tags)
            scrollable_code_block(
                content=prompt.content,
                label=f'Aperçu du prompt {prompt.title}',
                lang=prompt.language,
                max_height_classes='max-h-52',
            )
        _render_prompt_actions(prompt, dialog)


def prompts_section(copy: SectionCopy, prompts: Sequence[SystemPrompt]) -> None:
    with Section(section_id='prompts'):
        SectionHeader(copy.eyebrow, copy.title, copy.subtitle)
        with ui.element('div').classes('w-full grid grid-cols-1 lg:grid-cols-2 gap-6'):
            for prompt in prompts:
                _render_prompt_card(prompt)
