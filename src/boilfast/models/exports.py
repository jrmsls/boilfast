"""Pydantic models for export jobs (async long-running operations)."""

from datetime import UTC, datetime
from enum import Enum

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    queued = "queued"
    processing = "processing"
    done = "done"
    failed = "failed"


class ExportJob(BaseModel):
    """Long-running export job state."""

    id: str
    kind: str = Field(examples=["orders"])
    status: JobStatus = JobStatus.queued
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    result_url: str | None = None
    error: str | None = None
