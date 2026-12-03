"""Audit, Change, and Job mappers for converting OpenAPI DTOs to domain models."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Optional

from taurus_protect._internal.openapi.models.tgvalidatord_audit_trail import TgvalidatordAuditTrail
from taurus_protect._internal.openapi.models.tgvalidatord_job import TgvalidatordJob
from taurus_protect._internal.openapi.models.tgvalidatord_job_statistics import (
    TgvalidatordJobStatistics,
)
from taurus_protect._internal.openapi.models.tgvalidatord_job_status import TgvalidatordJobStatus
from taurus_protect.mappers._base import safe_datetime, safe_int, safe_string
from taurus_protect.models.audit import (
    Audit,
    AuditUser,
    Change,
    CreateChangeRequest,
    Job,
    JobStatistics,
    JobStatus,
)

if TYPE_CHECKING:
    pass  # For OpenAPI types when available


def audit_from_dto(dto: Optional[TgvalidatordAuditTrail]) -> Optional[Audit]:
    """Map a generated audit trail entry, reading only the fields it has."""
    if dto is None:
        return None
    user = dto.user
    return Audit(
        id=safe_string(dto.id),
        user=(
            AuditUser(
                id=user.id,
                external_user_id=user.external_user_id,
                email=user.email,
                deleted=user.deleted,
            )
            if user is not None
            else None
        ),
        entity=dto.entity,
        action=dto.action,
        sub_action=dto.sub_action,
        details=dto.details,
        creation_date=dto.creation_date,
    )


def audits_from_dto(dtos: Optional[List[Any]]) -> List[Audit]:
    """Convert list of OpenAPI audit DTOs to domain Audits."""
    if dtos is None:
        return []
    return [a for dto in dtos if (a := audit_from_dto(dto)) is not None]


def _resolve(dto: Any, snake_name: str, camel_name: str) -> Any:
    """Resolve a field value trying snake_case first, then camelCase."""
    val = getattr(dto, snake_name, None)
    if val is not None:
        return val
    return getattr(dto, camel_name, None)


def change_from_dto(dto: Any) -> Optional[Change]:
    """Convert OpenAPI change DTO to domain Change.

    Maps all fields from TgvalidatordChange:
    - creationDate -> created_at (matching Java @Mapping annotation)
    - tenantId string -> int (matching Java Integer.parseInt)
    """
    if dto is None:
        return None

    return Change(
        id=safe_string(getattr(dto, "id", None)),
        tenant_id=safe_int(_resolve(dto, "tenant_id", "tenantId")),
        creator_id=safe_string(_resolve(dto, "creator_id", "creatorId")),
        creator_external_id=safe_string(_resolve(dto, "creator_external_id", "creatorExternalId")),
        action=safe_string(getattr(dto, "action", None)),
        entity=safe_string(getattr(dto, "entity", None)),
        entity_id=safe_string(_resolve(dto, "entity_id", "entityId")),
        entity_uuid=safe_string(_resolve(dto, "entity_uuid", "entityUUID")),
        changes=getattr(dto, "changes", None),
        comment=safe_string(getattr(dto, "comment", None)),
        created_at=safe_datetime(_resolve(dto, "creation_date", "creationDate")),
    )


def changes_from_dto(dtos: Optional[List[Any]]) -> List[Change]:
    """Convert list of OpenAPI change DTOs to domain Changes."""
    if dtos is None:
        return []
    return [c for dto in dtos if (c := change_from_dto(dto)) is not None]


def create_change_request_to_dto(request: CreateChangeRequest) -> Dict[str, Any]:
    """Convert SDK CreateChangeRequest to OpenAPI DTO dict.

    Maps comment -> changeComment (matching Java ChangeMapper.toDTO).
    """
    dto: Dict[str, Any] = {
        "action": request.action,
        "entity": request.entity,
    }
    if request.entity_id is not None:
        dto["entityId"] = request.entity_id
    if request.changes is not None:
        dto["changes"] = request.changes
    if request.comment is not None:
        dto["changeComment"] = request.comment
    return dto


def job_from_dto(dto: Optional[TgvalidatordJob]) -> Optional[Job]:
    """Convert a generated job to the domain Job.

    Reads only fields the generated job has: ``name`` (its identity; there is no ``id``) and
    ``statistics``.
    """
    if dto is None:
        return None
    return Job(id=dto.name or "", name=dto.name or "", statistics=_job_statistics(dto.statistics))


def _job_status(dto: Optional[TgvalidatordJobStatus]) -> Optional[JobStatus]:
    if dto is None:
        return None
    return JobStatus(
        id=dto.id,
        started_at=dto.started_at,
        updated_at=dto.updated_at,
        timeout_at=dto.timeout_at,
        message=dto.message,
        status=dto.status,
    )


def _job_statistics(dto: Optional[TgvalidatordJobStatistics]) -> Optional[JobStatistics]:
    if dto is None:
        return None
    return JobStatistics(
        pending=dto.pending,
        successes=dto.successes,
        failures=dto.failures,
        last_success=_job_status(dto.last_success),
        last_failure=_job_status(dto.last_failure),
        avg_duration=dto.avg_duration,
        max_duration=dto.max_duration,
        min_duration=dto.min_duration,
    )


def jobs_from_dto(dtos: Optional[List[Any]]) -> List[Job]:
    """Convert list of OpenAPI job DTOs to domain Jobs."""
    if dtos is None:
        return []
    return [j for dto in dtos if (j := job_from_dto(dto)) is not None]
