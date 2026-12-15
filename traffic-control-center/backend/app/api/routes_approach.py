from fastapi import APIRouter
from app.data_providers import get_provider
from datetime import datetime

router = APIRouter(tags=["Approach"])

@router.get("/approach")
@router.get("/traffic/approach")
@router.get("/api/traffic/approach")
async def get_approaches():
    provider = get_provider()
    state = await provider.get_current_state()
    
    all_vehicles = (
        [v.model_dump() for v in state.active_vehicles]
        if getattr(state, "active_vehicles", None)
        else [v.model_dump() for app in state.approaches for v in app.vehicles]
    )

    return {
        "timestamp": datetime.now().isoformat(),
        "source": state.source,
        "confidence": state.confidence,
        "network_meta": getattr(state, "network_meta", {}) or {},
        "approaches": [app.model_dump() for app in state.approaches],
        "vehicles": all_vehicles
    }
