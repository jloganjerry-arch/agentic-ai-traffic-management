import { create } from 'zustand';

export const useConnectionStore = create((set) => ({
  sumoStatus: 'STANDBY',
  fastApiStatus: 'CONNECTING',
  mqttStatus: 'UNKNOWN',
  esp32Status: 'UNKNOWN',
  dataSource: 'unknown',
  confidence: 'unknown',
  latencyMs: null,
  lastHeartbeatAt: null,
  trendTimeRange: '15m',

  setSumoStatus: (status) => set({ sumoStatus: status }),
  setFastApiStatus: (status) => set({ fastApiStatus: status }),
  setMqttStatus: (status) => set({ mqttStatus: status }),
  setEsp32Status: (status) => set({ esp32Status: status }),
  setTrendTimeRange: (range) => set({ trendTimeRange: range }),

  updateHealthFromHeartbeat: (data) =>
    set({
      fastApiStatus: data.status || 'ONLINE',
      sumoStatus: data.source === 'sumo_simulation' ? 'ONLINE' : 'STANDBY',
      dataSource: data.source || 'unknown',
      confidence: data.confidence || 'exact',
      latencyMs: data.latency_ms ?? null,
      lastHeartbeatAt: data.timestamp || new Date().toISOString(),
    }),

  updateHardwareHealth: (hardwareData) =>
    set((state) => ({
      mqttStatus: hardwareData?.mqtt_broker_status || state.mqttStatus,
      esp32Status: hardwareData?.esp32_status || state.esp32Status,
    })),
}));
