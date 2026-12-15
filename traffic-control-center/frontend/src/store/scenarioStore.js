import { create } from 'zustand';

export const useScenarioStore = create((set) => ({
  activeScenario: 'normal',
  scenarioApproach: 'North',
  scenarioIntensity: 1.5,
  scenarioImpact: 'Nominal baseline traffic conditions across junction',

  emergencyVehicleType: 'ambulance',
  emergencyActive: false,
  emergencyRoute: 'North-South',

  signalMode: 'paired_corridor',

  setScenario: (scenario, approach = 'North', intensity = 1.5, impact = '') =>
    set((state) => ({
      activeScenario: scenario || 'normal',
      scenarioApproach: approach || 'North',
      scenarioIntensity: intensity ?? 1.5,
      scenarioImpact: impact || state.scenarioImpact,
      emergencyActive:
        scenario === 'emergency_corridor'
          ? true
          : scenario === 'normal'
          ? false
          : state.emergencyActive,
    })),

  syncFromBackend: (backendScenario) =>
    set((state) => {
      if (!backendScenario) return state;
      const sc = backendScenario.active_scenario || 'normal';
      return {
        activeScenario: sc,
        scenarioApproach: backendScenario.approach || state.scenarioApproach,
        scenarioIntensity: backendScenario.intensity ?? state.scenarioIntensity,
        scenarioImpact: backendScenario.description || state.scenarioImpact,
      };
    }),

  setEmergencyDispatch: (vehicleType = 'ambulance', route = 'North-South', active = true) =>
    set({
      emergencyVehicleType: vehicleType,
      emergencyRoute: route,
      emergencyActive: active,
      activeScenario: active ? 'emergency_corridor' : 'normal',
      scenarioApproach: route.includes('East') || route.includes('West') ? 'East' : 'North',
      scenarioImpact: active
        ? `Emergency ${vehicleType.toUpperCase()} dispatched on ${route} corridor.`
        : 'Nominal baseline traffic conditions across junction',
    }),

  setSignalMode: (mode) =>
    set({
      signalMode: mode === 'one_by_one' ? 'one_by_one' : 'paired_corridor',
    }),

  resetScenario: () =>
    set({
      activeScenario: 'normal',
      scenarioApproach: 'North',
      scenarioIntensity: 1.0,
      scenarioImpact: 'Nominal baseline traffic conditions across junction',
      emergencyActive: false,
      emergencyVehicleType: 'ambulance',
    }),
}));
