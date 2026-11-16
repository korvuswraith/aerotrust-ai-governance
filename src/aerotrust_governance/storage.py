import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from aerotrust_governance.models import Decision, GovernanceIntake, StoredAssessment


class AssessmentRepository:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS assessments (
                    assessment_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    intake_json TEXT NOT NULL,
                    decision_json TEXT NOT NULL
                )
                """
            )

    def save(self, intake: GovernanceIntake, decision: Decision) -> StoredAssessment:
        assessment = StoredAssessment(
            assessment_id=str(uuid4()),
            created_at=datetime.now(UTC),
            intake=intake,
            decision=decision,
        )
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO assessments VALUES (?, ?, ?, ?)",
                (
                    assessment.assessment_id,
                    assessment.created_at.isoformat(),
                    intake.model_dump_json(),
                    decision.model_dump_json(),
                ),
            )
        return assessment

    def list(self) -> list[StoredAssessment]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM assessments ORDER BY created_at DESC"
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def get(self, assessment_id: str) -> StoredAssessment | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM assessments WHERE assessment_id = ?",
                (assessment_id,),
            ).fetchone()
        return self._from_row(row) if row else None

    @staticmethod
    def _from_row(row: sqlite3.Row) -> StoredAssessment:
        return StoredAssessment(
            assessment_id=row["assessment_id"],
            created_at=datetime.fromisoformat(row["created_at"]),
            intake=GovernanceIntake.model_validate_json(row["intake_json"]),
            decision=Decision.model_validate_json(row["decision_json"]),
        )

