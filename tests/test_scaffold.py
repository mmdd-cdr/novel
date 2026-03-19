from novel_agents.config import Settings


def test_settings_defaults():
    settings = Settings()
    assert settings.max_iterations >= 1
    assert isinstance(settings.model, str)
