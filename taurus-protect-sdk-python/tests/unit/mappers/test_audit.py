"""Unit tests for audit, change, and job mappers."""

from types import SimpleNamespace

import pytest

from taurus_protect.mappers.audit import (
    audit_from_dto,
    audits_from_dto,
    change_from_dto,
    changes_from_dto,
    job_from_dto,
    jobs_from_dto,
)


class TestAuditFromDto:
    """From wire JSON. Until 1.1.0 the model had type/timestamp/description, which the API does not send."""

    def test_maps_all_fields(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_audit_trail import TgvalidatordAuditTrail

        dto = TgvalidatordAuditTrail.from_dict({
            "id": "a-1", "entity": "Request", "action": "Create", "subAction": "Outgoing",
            "details": "request 42", "creationDate": "2024-06-15T12:00:00Z",
            "user": {"id": "u-1", "externalUserId": "ext-1", "email": "a@example.com", "deleted": False},
        })
        a = audit_from_dto(dto)
        assert (a.id, a.entity, a.action, a.sub_action, a.details) == ("a-1", "Request", "Create", "Outgoing", "request 42")
        assert a.creation_date is not None and a.creation_date.year == 2024
        assert (a.user.id, a.user.external_user_id, a.user.email, a.user.deleted) == ("u-1", "ext-1", "a@example.com", False)

    def test_an_entry_without_a_user(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_audit_trail import TgvalidatordAuditTrail

        a = audit_from_dto(TgvalidatordAuditTrail.from_dict({"id": "a-2", "action": "Login"}))
        assert (a.id, a.action, a.user) == ("a-2", "Login", None)

    def test_returns_none_for_none(self) -> None:
        assert audit_from_dto(None) is None


class TestAuditsFromDto:
    def test_returns_empty_for_none(self) -> None:
        assert audits_from_dto(None) == []

    def test_maps_list(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_audit_trail import TgvalidatordAuditTrail

        dtos = [TgvalidatordAuditTrail.from_dict({"id": "1"}), TgvalidatordAuditTrail.from_dict({"id": "2"})]
        assert [a.id for a in audits_from_dto(dtos)] == ["1", "2"]


class TestChangeFromDto:
    """Tests for change_from_dto function."""

    def test_maps_all_fields(self) -> None:
        dto = SimpleNamespace(
            id="ch-1",
            tenant_id="42",
            creator_id="user-1",
            creator_external_id="ext-1",
            action="update",
            entity="businessrule",
            entity_id="100",
            entity_uuid="uuid-abc",
            changes={"rulevalue": "10"},
            comment="Config changed",
            creation_date="2024-01-15T10:30:00Z",
        )
        result = change_from_dto(dto)
        assert result is not None
        assert result.id == "ch-1"
        assert result.tenant_id == 42
        assert result.action == "update"
        assert result.entity == "businessrule"
        assert result.comment == "Config changed"
        assert result.created_at is not None

    def test_returns_none_for_none(self) -> None:
        assert change_from_dto(None) is None


class TestChangesFromDto:
    """Tests for changes_from_dto function."""

    def test_returns_empty_for_none(self) -> None:
        assert changes_from_dto(None) == []


class TestJobFromDto:
    """Tests for job_from_dto function."""

    # Field mapping is covered in test_job.py, from generated jobs.

    def test_returns_none_for_none(self) -> None:
        assert job_from_dto(None) is None


class TestJobsFromDto:
    """Tests for jobs_from_dto function."""

    def test_returns_empty_for_none(self) -> None:
        assert jobs_from_dto(None) == []
