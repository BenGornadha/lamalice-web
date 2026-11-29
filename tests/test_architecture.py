from __future__ import annotations

import ast
from pathlib import Path

from bootstrap import AppConfig, create_application
from infrastructure.system.scheduler import DailyRefreshScheduler
from infrastructure.youtube.credentials import YouTubeCredentials

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _extract_top_level_imports(file_path: Path) -> set[str]:
    tree = ast.parse(file_path.read_text(encoding='utf-8'), filename=str(file_path))
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split('.')[0])
    return imports


def _collect_layer_imports(layer_name: str) -> dict[str, set[str]]:
    layer_dir = PROJECT_ROOT / layer_name
    return {
        str(path.relative_to(PROJECT_ROOT)): _extract_top_level_imports(path)
        for path in sorted(layer_dir.rglob('*.py'))
    }


def _assert_forbidden_imports(layer_name: str, forbidden: set[str]) -> None:
    violations: list[str] = []
    for rel_path, imported in _collect_layer_imports(layer_name).items():
        illegal = sorted(imported & forbidden)
        if illegal:
            violations.append(f'{rel_path} imports forbidden modules: {", ".join(illegal)}')
    assert not violations, '\n'.join(violations)


class TestCleanArchitectureDependencyRule:
    def test_domain_has_zero_outer_or_framework_dependencies(self) -> None:
        forbidden = {
            'application',
            'infrastructure',
            'presentation',
            'bootstrap',
            'nicegui',
            'httpx',
            'apscheduler',
            'dotenv',
        }
        _assert_forbidden_imports('domain', forbidden)

    def test_application_depends_only_on_domain_and_stdlib(self) -> None:
        forbidden = {
            'infrastructure',
            'presentation',
            'bootstrap',
            'nicegui',
            'httpx',
            'apscheduler',
            'dotenv',
        }
        _assert_forbidden_imports('application', forbidden)

    def test_presentation_never_imports_infrastructure_or_bootstrap(self) -> None:
        _assert_forbidden_imports('presentation', {'infrastructure', 'bootstrap'})

    def test_infrastructure_never_imports_presentation_or_bootstrap(self) -> None:
        _assert_forbidden_imports('infrastructure', {'presentation', 'bootstrap'})


class TestCompositionRootAndLifecycle:
    def test_create_application_wires_end_to_end_portfolio_view(self, tmp_path: Path) -> None:
        config = AppConfig(
            port=8080,
            youtube_credentials=YouTubeCredentials(api_key='', channel_id=''),
            cache_path=tmp_path / 'youtube_channel_cache.json',
        )
        container = create_application(config)

        view = container.get_portfolio_view.execute()

        assert view.content.profile.site_name == 'LaMaliceCode'
        assert view.avatar_url.startswith('https://')
        assert view.latest_videos == ()

    def test_daily_refresh_scheduler_starts_and_shuts_down_cleanly(self) -> None:
        scheduler = DailyRefreshScheduler(job=lambda: None, hour=9, minute=0)
        scheduler.start()
        scheduler.shutdown()
