import { create } from 'zustand';

export const WORKSPACE_META = {
  overview: {
    id: 'overview',
    title: 'Overview',
    subtitle: 'Junction KPIs, signal phase summary, system health, and agent status',
  },
  simulation: {
    id: 'simulation',
    title: 'Live Simulation',
    subtitle: 'SUMO 4-way intersection telemetry, vehicle dynamics, and approach states',
  },
  agents: {
    id: 'agents',
    title: 'Agent Intelligence',
    subtitle: '5-agent decision pipeline, live inputs, reasoning, outputs, and handoffs',
  },
  analytics: {
    id: 'analytics',
    title: 'Traffic Analytics',
    subtitle: 'Real-time trends, approach performance breakdown, and AI congestion forecasts',
  },
  signals: {
    id: 'signals',
    title: 'Signal Control',
    subtitle: 'Authoritative signal phasing, clearance intervals, GLIDE tuning, and overrides',
  },
  hardware: {
    id: 'hardware',
    title: 'Hardware & Communication',
    subtitle: 'MQTT broker delivery, ESP32 execution acknowledgements, and node diagnostics',
  },
  scenarios: {
    id: 'scenarios',
    title: 'Scenario Management',
    subtitle: 'Traffic anomaly injection and emergency corridor preemption',
  },
  experiments: {
    id: 'experiments',
    title: 'Experiments & Reports',
    subtitle: 'Captured session benchmarks, dataset telemetry stream, and audit export',
  },
  settings: {
    id: 'settings',
    title: 'Settings',
    subtitle: 'System diagnostics, audio alerts, WebSocket health, and operations manual',
  },
};

export const useUIStore = create((set) => ({
  activeWorkspace: 'overview',
  isSidebarCollapsed: false,
  isMobileDrawerOpen: false,
  isGuideOpen: false,

  setActiveWorkspace: (workspace) => set({ activeWorkspace: workspace }),
  toggleSidebar: () => set((state) => ({ isSidebarCollapsed: !state.isSidebarCollapsed })),
  setSidebarCollapsed: (collapsed) => set({ isSidebarCollapsed: collapsed }),
  toggleMobileDrawer: () => set((state) => ({ isMobileDrawerOpen: !state.isMobileDrawerOpen })),
  setMobileDrawerOpen: (open) => set({ isMobileDrawerOpen: open }),
  setGuideOpen: (open) => set({ isGuideOpen: open }),
}));
