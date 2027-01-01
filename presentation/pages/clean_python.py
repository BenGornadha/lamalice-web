from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

_PAGES_DIRECTORY = Path(__file__).resolve().parent.parent / 'static' / 'clean_python'


def register_clean_python_pages(web_app: FastAPI) -> None:
    @web_app.get('/clean-python/confidentialite', include_in_schema=False)
    def privacy_page() -> FileResponse:
        return FileResponse(_PAGES_DIRECTORY / 'confidentialite.html')

    @web_app.get('/clean-python/assistance', include_in_schema=False)
    def support_page() -> FileResponse:
        return FileResponse(_PAGES_DIRECTORY / 'assistance.html')
