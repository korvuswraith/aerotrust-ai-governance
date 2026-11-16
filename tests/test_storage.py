from aerotrust_governance.engine import evaluate_governance
from aerotrust_governance.examples import initial_aerotrust_assessment
from aerotrust_governance.reporting import render_markdown_report
from aerotrust_governance.storage import AssessmentRepository


def test_repository_round_trip(tmp_path) -> None:
    repository = AssessmentRepository(tmp_path / "test.db")
    intake = initial_aerotrust_assessment()
    decision = evaluate_governance(intake)

    saved = repository.save(intake, decision)
    loaded = repository.get(saved.assessment_id)

    assert loaded == saved
    assert repository.list() == [saved]


def test_markdown_report_contains_auditable_decision(tmp_path) -> None:
    repository = AssessmentRepository(tmp_path / "test.db")
    intake = initial_aerotrust_assessment()
    saved = repository.save(intake, evaluate_governance(intake))

    report = render_markdown_report(saved)

    assert saved.assessment_id in report
    assert "Production authorized: **No**" in report
    assert "Missing critical evidence" in report

