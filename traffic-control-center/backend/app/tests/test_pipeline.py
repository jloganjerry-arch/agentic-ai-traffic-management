import asyncio
import time
from app.core.pipeline import pipeline
from app.data_providers.factory import get_provider
from app.mqtt.mqtt_client import mqtt_client

async def test_end_to_end_pipeline():
    print("--- Testing DataFlowPipeline under SUMO Provider ---")
    sumo_provider = get_provider(force_type="sumo")
    deadline = time.time() + 10.0
    while time.time() < deadline:
        st = await sumo_provider.get_current_state()
        if st.overview and st.overview.junction_occupancy is not None:
            break
        await asyncio.sleep(0.2)

    decision = await pipeline.run_step()
    assert decision["source"] == "sumo_simulation"
    assert decision["confidence"] == "exact"
    assert decision["supervisor_status"] == "APPROVED"
    assert "safety_validation" in decision
    assert decision["safety_mode"] in ("shadow", "enforced")
    assert len(pipeline.get_agent_status()["agents"]) == 5
    if decision["safety_status"] == "SAFE_TO_EXECUTE":
        assert decision["executed_on_hardware"] is True

    # Verify Dual-Fork: State is cached instantly for UI tap
    cached = pipeline.get_latest_decision()
    assert cached["decision_id"] == decision["decision_id"]
    assert cached["source"] == "sumo_simulation"

    print("--- Testing DataFlowPipeline under Camera Provider ---")
    get_provider(force_type="camera")

    cam_decision = await pipeline.run_step()
    assert cam_decision["source"] == "camera_yolo"
    assert cam_decision["confidence"] == "estimated"
    assert cam_decision["supervisor_status"] == "APPROVED"
    assert cam_decision["safety_status"] == "NOT_VERIFIABLE"
    assert cam_decision["safety_validation"]["is_safe"] is False
    if cam_decision["safety_mode"] == "enforced":
        assert cam_decision["executed_on_hardware"] is False
        assert cam_decision["mqtt_status"] == "BLOCKED_BY_SAFETY"

    cam_cached = pipeline.get_latest_decision()
    assert cam_cached["source"] == "camera_yolo"

    print("ALL DATA FLOW PIPELINE TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    asyncio.run(test_end_to_end_pipeline())
