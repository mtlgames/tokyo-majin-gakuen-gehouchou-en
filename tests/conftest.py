def pytest_configure(config):
    config.addinivalue_line("markers", "slow: whole-disc rebuild/scan tests (>10 s); the pre-commit hook skips them, `tools/check.py --full` runs them")
