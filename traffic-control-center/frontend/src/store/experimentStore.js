import { create } from 'zustand';

/**
 * Stores real observed backend telemetry snapshots captured by the operator
 * during live runs (e.g., Fixed Schedule vs Adaptive GLIDE, or Normal vs Rush Hour)
 * so they can be compared side-by-side in Experiments & Reports without fabricated baselines.
 */
export const useExperimentStore = create((set) => ({
  snapshots: [],

  captureSnapshot: (snapshot) =>
    set((state) => ({
      snapshots: [
        {
          id: `EXP-${Date.now().toString().slice(-6)}`,
          capturedAt: new Date().toISOString(),
          capturedTimeLabel: new Date().toLocaleTimeString(),
          ...snapshot,
        },
        ...state.snapshots,
      ].slice(0, 20),
    })),

  removeSnapshot: (id) =>
    set((state) => ({
      snapshots: state.snapshots.filter((s) => s.id !== id),
    })),

  clearSnapshots: () => set({ snapshots: [] }),
}));
