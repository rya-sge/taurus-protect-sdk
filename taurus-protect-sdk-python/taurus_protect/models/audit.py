"""Audit, Change, and Job models for Taurus-PROTECT SDK."""

from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from taurus_protect.models.pagination import CursorListOptions, CursorPage


class AuditUser(BaseModel):
    """The user an audit entry names. Same shape as the Go ``UserInfo``."""

    id: Optional[str] = None
    external_user_id: Optional[str] = None
    email: Optional[str] = None
    deleted: Optional[bool] = None

    model_config = {"frozen": True}


class Audit(BaseModel):
    """
    One audit trail entry, as the audits endpoint returns it. Same shape as the Go ``AuditTrail``.

    Until 1.1.0 this model had ``type``, ``timestamp`` and ``description``, which the API does not
    send, so every entry but its ``id`` was empty.
    """

    id: str = Field(description="Unique audit event identifier")
    user: Optional[AuditUser] = Field(default=None, description="User who performed the action")
    entity: Optional[str] = Field(default=None, description="Entity acted on, e.g. 'Request'")
    action: Optional[str] = Field(default=None, description="Action performed")
    sub_action: Optional[str] = None
    details: Optional[str] = Field(default=None, description="Free-text details")
    creation_date: Optional[datetime] = Field(default=None, description="When the action happened")

    model_config = {"frozen": True}


class Change(BaseModel):
    """Change record representing a configuration modification requiring approval."""

    id: str = Field(description="Unique change identifier")
    tenant_id: int = Field(default=0, description="Tenant ID")
    creator_id: str = Field(default="", description="Internal creator user ID")
    creator_external_id: str = Field(default="", description="External creator user ID")
    action: str = Field(default="", description="Action type (create, update, delete)")
    entity: str = Field(default="", description="Entity type (businessrule, user, group, etc)")
    entity_id: str = Field(default="", description="Entity ID")
    entity_uuid: str = Field(default="", description="Entity UUID")
    changes: Optional[Dict[str, str]] = Field(default=None, description="Map of field changes")
    comment: str = Field(default="", description="Change description")
    created_at: Optional[datetime] = Field(default=None, description="When the change was created")

    model_config = {"frozen": True}


class CreateChangeRequest(BaseModel):
    """Request to create a configuration change."""

    action: str = Field(description="Action type")
    entity: str = Field(description="Entity type")
    entity_id: Optional[str] = Field(default=None, description="Entity ID")
    changes: Optional[Dict[str, str]] = Field(default=None, description="Field changes")
    comment: Optional[str] = Field(default=None, description="Optional comment")

    model_config = {"frozen": True}


class ChangeResult(BaseModel):
    """
    One page of changes.

    Continue with ``ListChangesOptions(cursor=result.page.next_cursor)`` while
    ``result.page.has_more`` is true.
    """

    changes: List[Change] = Field(default_factory=list)
    page: CursorPage = Field(default_factory=CursorPage)

    model_config = {"frozen": True}


class ListChangesOptions(CursorListOptions):
    """
    Options for listing changes. Every field reaches the wire or is refused by name.

    ``page_size`` defaults to 20 and may not exceed 100; continue with
    ``cursor=result.page.next_cursor``. The approval queue accepts neither ``status``,
    ``creator_id`` nor ``entity_id``.
    """

    entity: Optional[str] = None
    entity_id: Optional[str] = None
    status: Optional[str] = None
    creator_id: Optional[str] = None
    sort_order: Optional[str] = None
    entity_ids: Optional[List[str]] = None
    entity_uuids: Optional[List[str]] = None


class JobStatus(BaseModel):
    """One run of a job: its last success or its last failure."""

    id: Optional[str] = None
    started_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    timeout_at: Optional[datetime] = None
    message: Optional[str] = None
    status: Optional[str] = None

    model_config = {"frozen": True}


class JobStatistics(BaseModel):
    """A job's run counters and durations. Counts are decimal strings, as on the wire."""

    pending: Optional[str] = None
    successes: Optional[str] = None
    failures: Optional[str] = None
    last_success: Optional[JobStatus] = None
    last_failure: Optional[JobStatus] = None
    avg_duration: Optional[str] = None
    max_duration: Optional[str] = None
    min_duration: Optional[str] = None

    model_config = {"frozen": True}


class Job(BaseModel):
    """Job record. A job is identified by its name, which is also its ``id``.

    Same shape as the Go, Java and TypeScript ``Job`` (``name`` + ``statistics``). Until 1.1.0
    it had ``type``, ``timestamp`` and ``description``, which the wire does not have, and
    dropped the statistics the wire does carry.
    """

    id: str = Field(description="Unique job identifier (the job name)")
    name: str = Field(default="", description="Job name")
    statistics: Optional[JobStatistics] = Field(default=None, description="Run counters and durations")

    model_config = {"frozen": True}
