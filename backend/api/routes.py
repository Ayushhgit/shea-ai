"""
API Routes for the SHEA system.
"""
from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel, Field
import uuid
from typing import Optional

from agents.orchestrator import orchestrator

router = APIRouter()


class WorkflowRequest(BaseModel):
    job_description: Optional[str] = Field(
        default=None,
        description="Custom job description. If not provided, uses a default Senior Software Engineer JD.",
        examples=["Looking for a Senior Data Scientist with 5+ years experience in Python, ML, and NLP."],
    )


DEFAULT_JD = (
    "Looking for a Senior Software Engineer with strong Python, FastAPI, "
    "and AI Agent experience. Must have 3+ years of experience building "
    "production systems. Skills required: Python, FastAPI, LLM integration, "
    "API design, async programming. Nice to have: Docker, Kubernetes, CI/CD."
)


@router.post("/start-workflow")
async def start_workflow(request: WorkflowRequest = WorkflowRequest(), background_tasks: BackgroundTasks = None):
    workflow_id = str(uuid.uuid4())
    jd = request.job_description or DEFAULT_JD
    background_tasks.add_task(orchestrator.run_pipeline, workflow_id, jd)
    return {
        "workflow_id": workflow_id,
        "status": "started",
        "job_description": jd,
    }


@router.get("/status/{workflow_id}")
async def get_status(workflow_id: str):
    state = orchestrator.state.get(workflow_id, "unknown")
    return {"workflow_id": workflow_id, "status": state}


@router.get("/logs/{workflow_id}")
async def get_logs(workflow_id: str):
    logs = orchestrator.logs.get(workflow_id, [])
    return {"workflow_id": workflow_id, "logs": logs}


@router.get("/metrics/{workflow_id}")
async def get_metrics(workflow_id: str):
    logs = orchestrator.logs.get(workflow_id, [])
    metrics: dict = {
        "total_attempts": 0,
        "failures_detected": 0,
        "fixes_applied": 0,
        "before_response_rate": None,
        "after_response_rate": None,
        "before_interviews": None,
        "after_interviews": None,
        "compliance_checks": 0,
        "channels_used": [],
    }

    channels_used = set()
    for log in logs:
        data = log.get("data")
        if not isinstance(data, dict):
            data = {}

        if log.get("step") == "Execution" and log.get("status") == "info":
            if data.get("metrics"):
                metrics["total_attempts"] = data.get("attempt", metrics["total_attempts"])
                if data.get("channel"):
                    channels_used.add(data["channel"])
        elif log.get("step") == "Critic" and log.get("status") == "failure":
            metrics["failures_detected"] += 1
        elif log.get("step") == "Strategy" and log.get("status") == "success":
            metrics["fixes_applied"] += 1
        elif log.get("step") == "Compliance" and log.get("status") == "success":
            metrics["compliance_checks"] += 1
        elif log.get("step") == "Pipeline Finished":
            before = data.get("before_metrics", {})
            after = data.get("after_metrics", {})
            if before:
                metrics["before_response_rate"] = before.get("response_rate")
                metrics["before_interviews"] = before.get("interviews_scheduled")
            if after:
                metrics["after_response_rate"] = after.get("response_rate")
                metrics["after_interviews"] = after.get("interviews_scheduled")

    metrics["channels_used"] = list(channels_used)
    return {"workflow_id": workflow_id, "metrics": metrics}


@router.get("/audit/{workflow_id}")
async def get_audit(workflow_id: str):
    trail = orchestrator.audit_trail.get(workflow_id, [])
    return {"workflow_id": workflow_id, "audit_trail": trail}


# ── Analytics endpoint — aggregate stats across all runs ──────────────
@router.get("/analytics")
async def get_analytics():
    """Aggregate analytics across all pipeline runs."""
    total_runs = len(orchestrator.state)
    completed = sum(1 for s in orchestrator.state.values() if s == "completed")
    failed = sum(1 for s in orchestrator.state.values() if s == "failed")
    running = sum(1 for s in orchestrator.state.values() if s == "running")

    all_improvements = []
    total_healing_events = 0
    total_compliance_checks = 0
    channels = set()

    for wf_id, logs in orchestrator.logs.items():
        for log in logs:
            data = log.get("data")
            if not isinstance(data, dict):
                data = {}

            if log.get("step") == "Strategy" and log.get("status") == "success":
                total_healing_events += 1
            if log.get("step") == "Compliance" and log.get("status") == "success":
                total_compliance_checks += 1
            if log.get("step") == "Execution" and data.get("channel"):
                channels.add(data["channel"])
            if log.get("step") == "Pipeline Finished" and log.get("status") == "success":
                before = data.get("before_metrics", {})
                after = data.get("after_metrics", {})
                if before and after:
                    br = before.get("response_rate", 0)
                    ar = after.get("response_rate", 0)
                    if br > 0:
                        all_improvements.append(((ar - br) / br) * 100)

    avg_improvement = sum(all_improvements) / len(all_improvements) if all_improvements else 0

    return {
        "total_runs": total_runs,
        "completed": completed,
        "failed": failed,
        "running": running,
        "success_rate": f"{(completed / total_runs * 100):.0f}%" if total_runs > 0 else "N/A",
        "total_healing_events": total_healing_events,
        "total_compliance_checks": total_compliance_checks,
        "avg_improvement_pct": f"{avg_improvement:.0f}%",
        "channels_used": list(channels),
        "system_status": "operational",
    }
