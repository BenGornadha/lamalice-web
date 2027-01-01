from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from presentation.pages.clean_python import register_clean_python_pages


@pytest.fixture
def client() -> TestClient:
    web_app = FastAPI()
    register_clean_python_pages(web_app)
    return TestClient(web_app)


@pytest.mark.parametrize(
    ('path', 'expected_title'),
    [
        ('/clean-python/confidentialite', 'Politique de confidentialité'),
        ('/clean-python/assistance', 'Assistance Clean Python'),
    ],
)
def test_page_is_readable_without_javascript(client: TestClient, path: str, expected_title: str) -> None:
    response = client.get(path)

    assert response.status_code == 200
    assert response.headers['content-type'].startswith('text/html')
    assert f'<h1>{expected_title}</h1>' in response.text
    assert 'mailto:lamalicecode@gmail.com' in response.text
