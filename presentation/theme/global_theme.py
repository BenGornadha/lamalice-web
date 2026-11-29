from __future__ import annotations

import html

from nicegui import ui

from presentation.theme.palette import ColorPalette, DEFAULT_PALETTE

GOOGLE_FONTS_HREF = (
    'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600'
    '&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap'
)

NAVBAR_SCRIPT = """<script>
(() => {
  if (!Object.hasOwn(HTMLElement.prototype, 'popover')) {
    const polyfill = document.createElement('script');
    polyfill.src = 'https://unpkg.com/@oddbird/popover-polyfill@latest/dist/popover.min.js';
    polyfill.defer = true;
    document.head.appendChild(polyfill);
  }
  const initNavbar = () => {
    const header = document.querySelector('.lm-site-header');
    const inner = header?.querySelector('.lm-header-inner');
    const menu = document.getElementById('site-nav-menu');
    if (!header || !inner || !menu || header.dataset.navReady === 'true') return;
    header.dataset.navReady = 'true';
    let lastCollapsedWidth = 0;

    const syncLayout = () => {
      const wasOpen = menu.matches(':popover-open') || menu.classList.contains(':popover-open');
      header.classList.add('is-measuring', 'is-wide');
      menu.removeAttribute('popover');
      const fits = inner.scrollWidth <= inner.clientWidth + 1;
      if (!fits) {
        header.classList.remove('is-wide');
        menu.setAttribute('popover', 'auto');
        lastCollapsedWidth = header.clientWidth;
        if (wasOpen && typeof menu.showPopover === 'function') menu.showPopover();
      }
      requestAnimationFrame(() => header.classList.remove('is-measuring'));
    };

    const observer = new ResizeObserver(() => {
      if (header.classList.contains('is-wide') || header.clientWidth > lastCollapsedWidth) {
        requestAnimationFrame(syncLayout);
      }
    });
    observer.observe(header);
    observer.observe(menu);
    menu.addEventListener('click', (event) => {
      if (event.target.closest('a') && menu.hasAttribute('popover') && typeof menu.hidePopover === 'function') {
        menu.hidePopover();
      }
    });
    syncLayout();
  };
  document.addEventListener('DOMContentLoaded', () => setTimeout(initNavbar, 50));
  window.addEventListener('load', initNavbar);
})();
</script>"""


def _build_meta_tags(title: str, description: str, theme_color: str) -> str:
    safe_title = html.escape(title, quote=True)
    safe_description = html.escape(description, quote=True)
    return (
        f'<meta name="description" content="{safe_description}">\n'
        f'<meta name="theme-color" content="{theme_color}">\n'
        f'<meta property="og:type" content="website">\n'
        f'<meta property="og:locale" content="fr_FR">\n'
        f'<meta property="og:title" content="{safe_title}">\n'
        f'<meta property="og:description" content="{safe_description}">\n'
        '<script>document.documentElement.lang = \'fr\';</script>'
    )


def _build_base_styles(palette: ColorPalette) -> str:
    return f"""
  :root {{
    --lm-bg: {palette.background};
    --lm-surface: {palette.surface};
    --lm-ink: {palette.text_primary};
    --lm-muted: {palette.text_secondary};
    --lm-accent: {palette.accent};
    --lm-accent-hover: {palette.accent_hover};
    --lm-border: {palette.border};
  }}
  html {{ scroll-padding-top: 5.5rem; }}
  body {{
    background-color: var(--lm-bg);
    background-image:
      radial-gradient(at 15% 10%, rgba(0, 102, 204, 0.06) 0px, transparent 45%),
      radial-gradient(at 85% 25%, rgba(15, 23, 42, 0.04) 0px, transparent 45%);
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--lm-ink);
    line-height: 1.55;
    -webkit-font-smoothing: antialiased;
  }}
  .nicegui-content {{ padding: 0 !important; gap: 0 !important; }}
  .font-mono {{ font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace !important; }}
  .lm-accent-text {{ color: var(--lm-accent); }}
  .lm-accent-bg {{ background-color: var(--lm-accent); }}
  .lm-accent-bg:hover {{ background-color: var(--lm-accent-hover); }}
  .group:hover .lm-group-accent-text {{ color: var(--lm-accent); }}
  .group:hover .lm-group-accent-bg {{ background-color: var(--lm-accent); }}
  .lm-featured-card {{ border: 2px solid rgba(0, 102, 204, 0.35); }}
  .stretched-link::after {{ content: ""; position: absolute; inset: 0; z-index: 1; }}
  @media (max-width: 1023px) {{ .lm-desktop-only {{ display: none; }} }}
"""


def _build_accessibility_and_motion_styles() -> str:
    return """
  .visually-hidden:where(:not(:focus-within, :active)) {
    position: absolute !important;
    clip-path: inset(50%) !important;
    overflow: hidden !important;
    width: 1px !important;
    height: 1px !important;
    margin: -1px !important;
    padding: 0 !important;
    border: 0 !important;
    white-space: nowrap !important;
  }
  .skip-link:focus {
    position: fixed;
    top: 1rem;
    left: 1rem;
    z-index: 100;
    padding: 0.75rem 1.25rem;
    border-radius: 9999px;
    background: var(--lm-ink);
    color: #FFFFFF;
    font-size: 0.875rem;
    font-weight: 600;
    text-decoration: none;
    box-shadow: 0 10px 25px rgba(15, 23, 42, 0.25);
  }
  :where(a:any-link, button, [tabindex="0"]):focus-visible {
    outline: 2px solid var(--lm-accent);
    outline-offset: 2px;
  }
  @media (prefers-reduced-motion: no-preference) {
    html { scroll-behavior: smooth; }
    .bento-lift {
      transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease;
    }
    .bento-lift:hover { transform: translateY(-3px); }
    .zoom-on-hover { transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1); }
    .group:hover .zoom-on-hover { transform: scale(1.04); }
  }
"""


def _build_navbar_styles() -> str:
    return """
  .lm-header-inner > * { flex-shrink: 0; white-space: nowrap; }
  .lm-site-header.is-measuring * { transition: none !important; }
  .lm-menu-button { anchor-name: --lm-menu-button; }
  .lm-site-menu {
    position: fixed;
    inset: auto;
    inset-block-start: 4.5rem;
    inset-block-start: anchor(--lm-menu-button bottom);
    inset-inline-end: 1rem;
    inline-size: min(80dvw, 18rem);
    max-inline-size: calc(100dvw - 2rem);
    block-size: fit-content;
    max-block-size: calc(100dvh - 6rem);
    margin: 0.5rem 0 0 0;
    padding: 0.75rem;
    overflow: auto;
    border-radius: 1.25rem;
    border: 1px solid rgba(226, 232, 240, 0.9);
    background: rgba(255, 255, 255, 0.98);
    box-shadow: 0 18px 40px -12px rgba(15, 23, 42, 0.18);
    list-style: none;
  }
  .lm-site-menu:is(:popover-open, .\\:popover-open) {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
  }
  @supports not selector(:popover-open) {
    .lm-site-menu[popover]:not(.\\:popover-open) { display: none; }
  }
  .lm-site-menu li a { width: 100%; justify-content: flex-start; }
  .lm-site-header.is-wide .lm-menu-button { display: none; }
  .lm-site-header.is-wide .lm-site-menu {
    position: static;
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 0.25rem;
    inline-size: auto;
    max-inline-size: none;
    block-size: auto;
    max-block-size: none;
    overflow: visible;
    margin: 0;
    padding: 0;
    border: 0;
    background: transparent;
    box-shadow: none;
  }
  .lm-site-header.is-wide .lm-site-menu li a { width: auto; justify-content: center; }
  .lm-site-header.is-wide .lm-site-menu::backdrop { display: none; }
"""


def build_head_html(
    palette: ColorPalette = DEFAULT_PALETTE,
    title: str = '',
    description: str = '',
) -> str:
    fonts = (
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        f'<link href="{GOOGLE_FONTS_HREF}" rel="stylesheet">'
    )
    meta = _build_meta_tags(title=title, description=description, theme_color=palette.background)
    css = f'<style>{_build_base_styles(palette)}{_build_accessibility_and_motion_styles()}{_build_navbar_styles()}</style>'
    return f'{meta}\n{fonts}\n{css}\n{NAVBAR_SCRIPT}'


def apply_global_theme(
    palette: ColorPalette = DEFAULT_PALETTE,
    title: str = '',
    description: str = '',
) -> None:
    ui.colors(
        primary=palette.accent,
        secondary=palette.text_secondary,
        accent=palette.accent,
    )
    ui.add_head_html(build_head_html(palette=palette, title=title, description=description))
