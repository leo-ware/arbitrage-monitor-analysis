def test_addition():
    assert 1 + 1 == 2


def test_string_contains():
    assert "arb" in "arbitrage-finder"


def test_truthy_config_placeholder():
    # Replace with a real configuration/initialization test when you wire up the app.
    config_loaded = True
    assert config_loaded
