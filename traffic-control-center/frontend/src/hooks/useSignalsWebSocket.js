import { useState, useEffect, useRef } from 'react';
import { wsSignals } from '../api/websocket';

// Module-level synchronized signal state driven strictly by authoritative backend frames.
let sharedSignals = [];
let sharedMeta = {
  source: null,
  confidence: null,
  decisionId: null,
  signalMode: 'paired_corridor',
  simulationTime: null,
  phaseId: null,
  remainingTime: null,
  targetApproach: null,
  durations: null,
  adaptiveStatus: null,
  adaptiveEvent: '',
  lastSyncAt: null,
};

const signalSubscribers = new Set();

function notifySubscribers() {
  const snapshotSignals = [...sharedSignals];
  const snapshotMeta = { ...sharedMeta };
  signalSubscribers.forEach((callback) => callback(snapshotSignals, snapshotMeta));
}

function normalizeSignals(rawSignals = []) {
  return rawSignals.map((sig) => {
    const remaining =
      sig.remaining_time !== undefined
        ? sig.remaining_time
        : sig.timer_remaining !== undefined
        ? sig.timer_remaining
        : 0;
    const phaseDuration =
      sig.phase_end_time && sig.phase_start_time !== undefined && sig.phase_end_time > sig.phase_start_time
        ? Math.round(sig.phase_end_time - sig.phase_start_time)
        : sig.max_timer || Math.max(remaining, 1);
    return {
      ...sig,
      timer_remaining: remaining,
      remaining_time: remaining,
      max_timer: phaseDuration,
    };
  });
}

// Track global WS connection & stale state
let wsInitialized = false;
function ensureGlobalWsListener() {
  if (wsInitialized) return;
  wsInitialized = true;

  wsSignals.subscribe((data) => {
    if (
      data.event === 'signal_state_sync' ||
      data.event === 'signal_phase_change' ||
      data.event === 'SIGNAL_UPDATE'
    ) {
      const incomingSimTime = data.simulation_time ?? data.signals?.[0]?.simulation_time;
      const incomingPhaseId = data.phase_id ?? data.signals?.[0]?.phase_id;

      if (
        incomingSimTime !== undefined &&
        incomingPhaseId !== undefined &&
        sharedMeta.simulationTime !== null &&
        incomingSimTime < sharedMeta.simulationTime &&
        incomingPhaseId === sharedMeta.phaseId
      ) {
        return;
      }

      if (Array.isArray(data.signals) && data.signals.length > 0) {
        sharedSignals = normalizeSignals(data.signals);
      }

      sharedMeta = {
        source: data.source ?? sharedMeta.source,
        confidence: data.confidence ?? sharedMeta.confidence,
        decisionId: data.decision_id ?? data.signals?.[0]?.decision_id ?? sharedMeta.decisionId,
        signalMode: data.signal_mode ?? sharedMeta.signalMode,
        simulationTime: incomingSimTime ?? sharedMeta.simulationTime,
        phaseId: incomingPhaseId ?? sharedMeta.phaseId,
        remainingTime:
          data.remaining_time ?? data.signals?.[0]?.remaining_time ?? sharedMeta.remainingTime,
        targetApproach: data.target_approach ?? sharedMeta.targetApproach,
        durations: data.durations ?? sharedMeta.durations,
        adaptiveStatus: data.adaptive_status ?? sharedMeta.adaptiveStatus,
        adaptiveEvent: data.adaptive_event ?? sharedMeta.adaptiveEvent,
        lastSyncAt: Date.now(),
      };

      notifySubscribers();
    }
  });
}

ensureGlobalWsListener();

/**
 * Returns authoritative backend-synchronized signal telemetry, metadata, and WS status.
 */
export function useSignalsTelemetry(initialSignals = []) {
  const [signals, setSignals] = useState(() =>
    sharedSignals.length > 0
      ? sharedSignals
      : Array.isArray(initialSignals) && initialSignals.length > 0
      ? normalizeSignals(initialSignals)
      : []
  );
  const [meta, setMeta] = useState(() => ({ ...sharedMeta }));
  const [wsStatus, setWsStatus] = useState(() => wsSignals.status);
  const seededInitialRef = useRef(false);

  useEffect(() => {
    if (
      !seededInitialRef.current &&
      sharedSignals.length === 0 &&
      Array.isArray(initialSignals) &&
      initialSignals.length > 0
    ) {
      seededInitialRef.current = true;
      sharedSignals = normalizeSignals(initialSignals);
      notifySubscribers();
    }
  }, [initialSignals]);

  useEffect(() => {
    const handleUpdate = (updatedSignals, updatedMeta) => {
      setSignals(updatedSignals);
      setMeta(updatedMeta);
    };
    signalSubscribers.add(handleUpdate);

    if (sharedSignals.length > 0) {
      setSignals([...sharedSignals]);
      setMeta({ ...sharedMeta });
    }

    const unsubStatus = wsSignals.subscribeStatus((status) => {
      setWsStatus(status);
    });

    return () => {
      signalSubscribers.delete(handleUpdate);
      unsubStatus();
    };
  }, []);

  const isStale = meta.lastSyncAt ? Date.now() - meta.lastSyncAt > 5000 : wsStatus !== 'CONNECTED';

  return { signals, meta, wsStatus, isStale };
}

/**
 * Backward-compatible hook returning the synchronized signals array.
 */
export function useSignalsWebSocket(initialSignals = []) {
  const { signals } = useSignalsTelemetry(initialSignals);
  return signals;
}
