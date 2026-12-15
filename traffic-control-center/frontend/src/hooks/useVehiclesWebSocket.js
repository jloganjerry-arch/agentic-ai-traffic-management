import { useState, useEffect } from 'react';
import { wsVehicles } from '../api/websocket';
import { DEFAULT_NETWORK_META } from '../components/simulation/3d/sumoCoordTransform';

let latestFrame = {
  vehicles: [],
  approaches: [],
  signals: [],
  overview: null,
  networkMeta: DEFAULT_NETWORK_META,
  stepId: 0,
  simTimeS: 0,
  source: null,
};

const frameSubscribers = new Set();
let wsBootstrapped = false;

function initVehiclesWs() {
  if (wsBootstrapped) return;
  wsBootstrapped = true;

  wsVehicles.subscribe((data) => {
    if (data?.event === 'vehicle_frame') {
      latestFrame = {
        vehicles: Array.isArray(data.vehicles) ? data.vehicles : [],
        approaches: Array.isArray(data.approaches) ? data.approaches : latestFrame.approaches,
        signals: Array.isArray(data.signals) ? data.signals : latestFrame.signals,
        overview: data.overview || latestFrame.overview,
        networkMeta: data.network_meta || latestFrame.networkMeta || DEFAULT_NETWORK_META,
        stepId: data.step_id ?? latestFrame.stepId,
        simTimeS: data.sim_time_s ?? latestFrame.simTimeS,
        source: data.source || latestFrame.source,
      };
      frameSubscribers.forEach((cb) => cb(latestFrame));
    }
  });
}

initVehiclesWs();

/**
 * Live WebSocket vehicle telemetry hook subscribing to backend /ws/vehicles frames.
 */
export function useVehiclesWebSocket() {
  const [frame, setFrame] = useState(latestFrame);
  const [wsStatus, setWsStatus] = useState(wsVehicles.status);

  useEffect(() => {
    const unsubFrame = (next) => setFrame({ ...next });
    frameSubscribers.add(unsubFrame);
    const unsubStatus = wsVehicles.subscribeStatus((st) => setWsStatus(st));
    return () => {
      frameSubscribers.delete(unsubFrame);
      unsubStatus();
    };
  }, []);

  return {
    ...frame,
    wsStatus,
  };
}
