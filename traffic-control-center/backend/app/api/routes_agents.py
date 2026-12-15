from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.pipeline import pipeline
from app.data_providers.factory import get_provider

router = APIRouter(tags=["Agents"])


class SafetyModeRequest(BaseModel):
    mode: str


@router.get("/agents")
@router.get("/agents/status")
@router.get("/api/agents/status")
async def get_agent_status():
    return pipeline.get_agent_status()


@router.get("/agents/safety/audit")
@router.get("/api/agents/safety/audit")
async def get_safety_audit(limit: int = 20):
    return {
        "pipeline_audit": pipeline.get_shadow_audit_log(limit=limit),
        "latest_verdict": pipeline.latest_safety_verdict,
    }


@router.post("/agents/safety/mode")
@router.post("/api/agents/safety/mode")
async def set_safety_mode(req: SafetyModeRequest):
    provider = get_provider()
    if not hasattr(provider, "set_safety_mode"):
        raise HTTPException(status_code=400, detail="Active provider does not manage safety rollout modes.")
    try:
        mode = provider.set_safety_mode(req.mode)
        return {"status": "ok", "safety_mode": mode}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
