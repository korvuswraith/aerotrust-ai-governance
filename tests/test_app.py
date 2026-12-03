from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_streamlit_app_starts(tmp_path, monkeypatch) -> None:
    project_root = Path(__file__).parents[1]
    monkeypatch.chdir(tmp_path)

    app = AppTest.from_file(project_root / "app.py").run()

    assert not app.exception
    assert app.title[0].value == "AeroTrust — AI use-case risk triage"
    assert [tab.label for tab in app.tabs] == [
        "New assessment",
        "Decision history",
        "Evidence guide",
    ]

