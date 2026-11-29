from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ColorPalette:
    background: str = '#F5F5F7'
    surface: str = '#FFFFFF'
    text_primary: str = '#1D1D1F'
    text_secondary: str = '#6E6E73'
    accent: str = '#0066CC'
    accent_hover: str = '#0055B3'
    border: str = '#E5E5EA'


DEFAULT_PALETTE = ColorPalette()
