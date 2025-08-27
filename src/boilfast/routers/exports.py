"""Export jobs router showing 202 + Location polling pattern (no sleeps)."""

import logging
from dataclasses import dataclass
from enum import Enum

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Response,
    status,
)
from fastapi.responses import PlainTextResponse
from fastapi_mail import FastMail, MessageSchema, MessageType

from boilfast.config import get_settings
from boilfast.core.auth import require_scopes
from boilfast.core.deps import get_fastmail
from boilfast.routers.orders import ORDERS

router = APIRouter()
claims_read = require_scopes({"orders:read"})


class JobStatus(str, Enum):
    queued = "queued"
    done = "done"


@dataclass
class ExportJob:
    id: str
    status: JobStatus


JOBS: dict[str, ExportJob] = {}
RESULTS: dict[str, str] = {}


async def _complete_job(job_id: str, fm: FastMail | None = None) -> None:
    """Complete the job quickly and store a CSV in-memory.

    Production note:
      - Replace this with a real queue/worker for true async processing.
    """
    job = JOBS.get(job_id)
    if not job:
        return
    lines = ["id,customer_id,status"]
    for o in ORDERS.values():
        lines.append(f"{o.id},{o.customer_id},{o.status}")
    csv = "\n".join(lines)
    RESULTS[job_id] = csv
    job.status = JobStatus.done

    # Optional notification
    try:
        if fm:
            s = get_settings()
            msg = MessageSchema(
                subject="Export job done",
                recipients=[s.email_from],
                body=f"Export {job_id} completed.",
                subtype=MessageType.plain,
            )
            await fm.send_message(msg)
    except Exception as exc:  # noqa: BLE001
        logging.getLogger(__name__).warning("Export email failed: %s", exc)


@router.post(
    "/orders",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=ExportJob,
)
async def export_orders(
    background: BackgroundTasks,
    response: Response,
    fm: FastMail = Depends(get_fastmail),
    _: dict = Depends(claims_read),
) -> ExportJob:
    job_id = str(len(JOBS) + 1)
    job = ExportJob(id=job_id, status=JobStatus.queued)
    JOBS[job_id] = job

    response.headers["Location"] = f"/v1/exports/{job_id}"
    background.add_task(_complete_job, job_id, fm)
    return job


@router.get("/{job_id}", response_model=ExportJob)
async def get_job(job_id: str, _: dict = Depends(claims_read)) -> ExportJob:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(
            status_code=404,
            detail={"code": "JOB_NOT_FOUND", "message": "Job not found"},
        )
    return job


@router.get("/{job_id}/result")
async def get_job_result(
    job_id: str,
    _: dict = Depends(claims_read),
) -> PlainTextResponse:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(
            status_code=404,
            detail={"code": "JOB_NOT_FOUND", "message": "Job not found"},
        )
    if job.status != JobStatus.done:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "JOB_NOT_READY",
                "message": "Job not completed yet",
            },
        )
    csv = RESULTS.get(job_id, "")
    return PlainTextResponse(csv, media_type="text/csv; charset=utf-8")
