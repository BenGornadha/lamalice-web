from infrastructure.content.static_portfolio_repository import StaticPortfolioRepository


class TestStaticPortfolioRepository:
    def test_loads_complete_valid_portfolio_content(self) -> None:
        content = StaticPortfolioRepository().load()

        assert content.profile.site_name == 'LaMaliceCode'
        assert len(content.profile.pillars) >= 2
        assert len(content.prompts) == 2
        assert len(content.game.metrics) == 6
        assert len(content.game.store_badges) == 3
        assert len(content.contact_links) >= 4

    def test_keywords_and_identity_reflect_clean_code_not_ui_framework(self) -> None:
        content = StaticPortfolioRepository().load()
        lowered_keywords = [kw.lower() for kw in content.profile.keywords]

        assert all('nicegui' not in kw for kw in lowered_keywords)
        assert 'nicegui' not in content.profile.footer_signature.lower()
        assert 'nicegui' not in content.profile.bio.lower()
        assert 'clean code' in lowered_keywords
        assert 'solid' in lowered_keywords
        assert 'srp' in lowered_keywords

    def test_prompts_preserve_metadata_and_language_codes(self) -> None:
        content = StaticPortfolioRepository().load()
        languages = {prompt.language for prompt in content.prompts}

        assert languages == {'fr', 'en'}
        for prompt in content.prompts:
            assert len(prompt.content) > 100
            assert len(prompt.tags) >= 3
