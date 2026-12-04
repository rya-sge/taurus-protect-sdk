"""Unit tests for job mapper functions.

Fixtures are generated jobs built from wire JSON. The mapper used to read ``type``,
``timestamp`` and ``description``, which the wire does not have, and dropped the statistics
it does carry.
"""

from datetime import datetime, timezone

from taurus_protect._internal.openapi.models.tgvalidatord_job import TgvalidatordJob
from taurus_protect.mappers.audit import job_from_dto, jobs_from_dto
from taurus_protect.models.audit import Job, JobStatistics, JobStatus


class TestJobFromDto:
    def test_maps_every_wire_field(self) -> None:
        dto = TgvalidatordJob.from_dict(
            {
                "name": "wallet-sync",
                "statistics": {
                    "pending": "1",
                    "successes": "40",
                    "failures": "2",
                    "lastSuccess": {
                        "id": "run-40",
                        "startedAt": "2024-06-15T12:00:00Z",
                        "updatedAt": "2024-06-15T12:00:05Z",
                        "timeoutAt": "2024-06-15T12:10:00Z",
                        "message": "ok",
                        "status": "SUCCESS",
                    },
                    "lastFailure": {"id": "run-38", "status": "FAILURE", "message": "timeout"},
                    "avgDuration": "4s",
                    "maxDuration": "9s",
                    "minDuration": "1s",
                },
            }
        )
        assert job_from_dto(dto) == Job(
            id="wallet-sync",
            name="wallet-sync",
            statistics=JobStatistics(
                pending="1",
                successes="40",
                failures="2",
                last_success=JobStatus(
                    id="run-40",
                    started_at=datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc),
                    updated_at=datetime(2024, 6, 15, 12, 0, 5, tzinfo=timezone.utc),
                    timeout_at=datetime(2024, 6, 15, 12, 10, 0, tzinfo=timezone.utc),
                    message="ok",
                    status="SUCCESS",
                ),
                last_failure=JobStatus(id="run-38", status="FAILURE", message="timeout"),
                avg_duration="4s",
                max_duration="9s",
                min_duration="1s",
            ),
        )

    def test_a_job_without_statistics(self) -> None:
        assert job_from_dto(TgvalidatordJob.from_dict({"name": "export"})) == Job(id="export", name="export")

    def test_returns_none_for_none(self) -> None:
        assert job_from_dto(None) is None


class TestJobsFromDto:
    def test_maps_list(self) -> None:
        dtos = [TgvalidatordJob.from_dict({"name": "j1"}), TgvalidatordJob.from_dict({"name": "j2"})]
        assert [j.name for j in jobs_from_dto(dtos)] == ["j1", "j2"]

    def test_returns_empty_for_none(self) -> None:
        assert jobs_from_dto(None) == []

    def test_filters_none_dtos(self) -> None:
        assert len(jobs_from_dto([None, TgvalidatordJob.from_dict({"name": "j1"})])) == 1
