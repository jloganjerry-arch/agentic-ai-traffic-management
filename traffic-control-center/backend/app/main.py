from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logger import logger
from app.api import (
    routes_system,
    routes_overview,
    routes_approach,
    routes_signals,
    routes_agents,
    routes_trends,
    routes_dataset,
    routes_hardware,
    routes_logs,
    routes_decision,
    routes_prediction,
    routes_scenario,
)
from app.websocket.live_feed import (
    manager,
    signals_manager,
    logs_manager,
    heartbeat_manager,
    vehicles_manager,
)
from app.data_providers import get_provider
from app.mqtt.mqtt_client import mqtt_client
from app.core.pipeline import pipeline
from datetime import datetime
import asyncio
import json
import time

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Telemetry broadcast task (1 Hz for real-time second-by-second signal transitions including YELLOW clearance)
async def run_signal_telemetry_loop():
    logger.info("Authoritative 1 Hz signal telemetry broadcaster loop started.")
    while True:
        try:
            await pipeline.broadcast_signal_telemetry()
        except Exception as e:
            logger.error(f"Error in signal telemetry loop: {e}")
        await asyncio.sleep(1.0)

# Background AI multi-agent decision pipeline runner (evaluated every 3s)
async def run_pipeline_loop():
    mqtt_client.connect()
    logger.info("Background DataFlowPipeline loop started.")
    while True:
        try:
            await pipeline.run_step()
        except Exception as e:
            logger.error(f"Error in pipeline loop step: {e}")
        await asyncio.sleep(3) # Periodic AI decision refresh every 3s

async def run_vehicle_telemetry_loop():
    """Streams real-time TraCI vehicle frames cleanly whenever SUMO advances a step."""
    last_key = None
    while True:
        try:
            if vehicles_manager.active_connections:
                provider = get_provider()
                state = await provider.get_current_state()
                meta = getattr(state, "network_meta", {}) or {}
                step_id = getattr(state.overview, "step_id", 0)
                cur_key = (
                    step_id,
                    meta.get("config_id"),
                    meta.get("is_paused"),
                    meta.get("sim_speed"),
                    state.overview.current_signal_phase,
                )
                if cur_key != last_key:
                    last_key = cur_key
                    await vehicles_manager.broadcast({
                        "event": "vehicle_frame",
                        "timestamp": datetime.now().isoformat(),
                        "source": state.source,
                        "confidence": state.confidence,
                        "step_id": step_id,
                        "sim_time_s": getattr(state.overview, "sim_time_s", 0.0),
                        "network_meta": meta,
                        "overview": state.overview.model_dump(),
                        "approaches": [app.model_dump() for app in state.approaches],
                        "signals": [sig.model_dump() for sig in state.signals],
                        "vehicles": [v.model_dump() for v in getattr(state, "active_vehicles", [])],
                    })
        except Exception as e:
            logger.warning(f"Vehicle WS loop warning: {e}")
        await asyncio.sleep(0.10)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(run_signal_telemetry_loop())
    asyncio.create_task(run_pipeline_loop())
    asyncio.create_task(run_vehicle_telemetry_loop())

# Include Routers under both /api/v1 and /api
for prefix in [settings.API_V1_STR, "/api"]:
    app.include_router(routes_system.router, prefix=prefix)
    app.include_router(routes_overview.router, prefix=prefix)
    app.include_router(routes_approach.router, prefix=prefix)
    app.include_router(routes_signals.router, prefix=prefix)
    app.include_router(routes_agents.router, prefix=prefix)
    app.include_router(routes_trends.router, prefix=prefix)
    app.include_router(routes_dataset.router, prefix=prefix)
    app.include_router(routes_hardware.router, prefix=prefix)
    app.include_router(routes_logs.router, prefix=prefix)
    app.include_router(routes_decision.router, prefix=prefix)
    app.include_router(routes_prediction.router, prefix=prefix)
    app.include_router(routes_scenario.router, prefix=prefix)

@app.get("/")
async def root():
    provider = get_provider()
    state = await provider.get_current_state()
    return {
        "system": settings.PROJECT_NAME,
        "status": "ONLINE",
        "timestamp": datetime.now().isoformat(),
        "source": state.source,
        "confidence": state.confidence,
        "data_source_type": settings.DATA_SOURCE_TYPE,
        "docs": "/docs"
    }

# ---------------------------------------------------------------------------
# WebSocket Endpoints (Section 3.2)
# ---------------------------------------------------------------------------

@app.websocket("/ws/signals")
async def websocket_signals(websocket: WebSocket):
    await signals_manager.connect(websocket)
    logger.info("WebSocket /ws/signals client connected")
    try:
        # Initial state push
        provider = get_provider()
        state = await provider.get_current_state()
        await websocket.send_text(json.dumps({
            "event": "signal_state_sync",
            "timestamp": datetime.now().isoformat(),
            "source": state.source,
            "confidence": state.confidence,
            "signals": [sig.model_dump() for sig in state.signals]
        }))
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        signals_manager.disconnect(websocket)
        logger.info("WebSocket /ws/signals client disconnected")

@app.websocket("/ws/logs")
async def websocket_logs(websocket: WebSocket):
    await logs_manager.connect(websocket)
    logger.info("WebSocket /ws/logs client connected")
    try:
        await websocket.send_text(json.dumps({
            "event": "log_stream_connected",
            "timestamp": datetime.now().isoformat(),
            "message": "Connected to real-time system log stream"
        }))
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        logs_manager.disconnect(websocket)
        logger.info("WebSocket /ws/logs client disconnected")

@app.websocket("/ws/heartbeat")
async def websocket_heartbeat(websocket: WebSocket):
    await heartbeat_manager.connect(websocket)
    logger.info("WebSocket /ws/heartbeat client connected")
    try:
        while True:
            t0 = time.perf_counter()
            provider = get_provider()
            state = await provider.get_current_state()
            telemetry_latency_ms = round((time.perf_counter() - t0) * 1000.0, 3)
            await websocket.send_text(json.dumps({
                "event": "heartbeat",
                "timestamp": datetime.now().isoformat(),
                "status": "ONLINE",
                "source": state.source,
                "confidence": state.confidence,
                "latency_ms": telemetry_latency_ms
            }))
            await asyncio.sleep(1) # Connection health for top nav every 1s
    except WebSocketDisconnect:
        heartbeat_manager.disconnect(websocket)
        logger.info("WebSocket /ws/heartbeat client disconnected")

@app.websocket("/ws/vehicles")
async def websocket_vehicles(websocket: WebSocket):
    await vehicles_manager.connect(websocket)
    logger.info("WebSocket /ws/vehicles client connected")
    try:
        provider = get_provider()
        state = await provider.get_current_state()
        meta = getattr(state, "network_meta", {}) or {}
        await websocket.send_text(json.dumps({
            "event": "vehicle_frame",
            "timestamp": datetime.now().isoformat(),
            "source": state.source,
            "confidence": state.confidence,
            "step_id": getattr(state.overview, "step_id", 0),
            "sim_time_s": getattr(state.overview, "sim_time_s", 0.0),
            "network_meta": meta,
            "overview": state.overview.model_dump(),
            "approaches": [app.model_dump() for app in state.approaches],
            "signals": [sig.model_dump() for sig in state.signals],
            "vehicles": [v.model_dump() for v in getattr(state, "active_vehicles", [])],
        }))
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        vehicles_manager.disconnect(websocket)
        logger.info("WebSocket /ws/vehicles client disconnected")

@app.websocket(settings.WS_PATH)
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    logger.info("WebSocket live feed connected")
    try:
        while True:
            provider = get_provider()
            state = await provider.get_current_state()
            await websocket.send_text(json.dumps({
                "event": "telemetry_update",
                "timestamp": datetime.now().isoformat(),
                "overview": state.overview.model_dump()
            }))
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket live feed disconnected")
