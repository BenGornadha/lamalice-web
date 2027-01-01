from __future__ import annotations

import logging
import threading

from nicegui import app, ui

from bootstrap import ApplicationContainer, create_application
from presentation.pages.clean_python import register_clean_python_pages
from presentation.pages.home import render_home_page


def _warm_cache_in_background(container: ApplicationContainer) -> None:
    if container.refresh_channel_snapshot.is_cache_fresh():
        return
    threading.Thread(
        target=container.refresh_channel_snapshot.execute,
        name='youtube-cache-warmup',
        daemon=True,
    ).start()


def register_application(container: ApplicationContainer) -> None:
    @ui.page('/', title=container.page_title, language='fr')
    def index_page() -> None:
        view = container.get_portfolio_view.execute()
        render_home_page(view, container.palette)

    register_clean_python_pages(app)

    app.on_startup(container.scheduler.start)
    app.on_startup(lambda: _warm_cache_in_background(container))
    app.on_shutdown(container.scheduler.shutdown)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(name)s: %(message)s')
    logging.getLogger('httpx').setLevel(logging.WARNING)
    container = create_application()
    register_application(container)
    ui.run(
        title=container.page_title,
        host='0.0.0.0',
        port=container.config.port,
        reload=False,
        dark=False,
        language='fr',
        show=False,
    )


if __name__ in {'__main__', '__mp_main__'}:
    main()
