"""Each test suite uses a new project with synthetic fixtures only."""
import json
from pathlib import Path


def cases(suite):
    rows = json.loads(Path(__file__).with_name(suite+".json").read_text(encoding="utf-8"))
    assert isinstance(rows, list) and rows
    return rows


def fixtures(folder, suite):
    if suite == "grafika":
        import grafika_fixtures
        grafika_fixtures.create(folder)
