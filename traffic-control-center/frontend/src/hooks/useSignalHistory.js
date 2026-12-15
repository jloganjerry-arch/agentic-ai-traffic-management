import { useState, useEffect, useRef } from 'react';
import { wsSignals } from '../api/websocket';

// Module-level transition history buffer so switching pages doesn't lose recorded transitions
let sharedHistory = [];
let lastSignature = null;
const historySubscribers = new Set();
let listenerStarted = false;

function derivePhaseSignature(signals = []) {
  if (!Array.isArray(signals) || signals.length === 0) return null;
  return signals
    .map((s) => `${s.direction?.[0] || '?'}:${(s.state || 'RED').toUpperCase()}`)
    .join('|');
}

function summarizePhase(signals = []) {
  const activeGreen = signals.filter((s) => (s.state || '').toUpperCase() === 'GREEN').map((s) => s.direction);
  const activeYellow = signals.filter((s) => (s.state || '').toUpperCase() === 'YELLOW').map((s) => s.direction);
  if (activeYellow.length > 0) return `${activeYellow.join('+')} YELLOW`;
  if (activeGreen.length > 0) return `${activeGreen.join('+')} GREEN`;
  return 'ALL RED';
}

function startHistoryListener() {
  if (listenerStarted) return;
  listenerStarted = true;

  wsSignals.subscribe((data) => {
    if (
      (data.event === 'signal_state_sync' || data.event === 'signal_phase_change') &&
      Array.isArray(data.signals) &&
      data.signals.length > 0
    ) {
      const sig = derivePhaseSignature(data.signals);
      if (sig && sig !== lastSignature) {
        const prevPhase = lastSignature ? summarizePhaseFromSig(lastSignature) : 'INIT';
        const nextPhase = summarizePhase(data.signals);
        lastSignature = sig;

        const entry = {
          id: `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
          timestamp: data.timestamp
            ? new Date(data.timestamp).toLocaleTimeString()
            : new Date().toLocaleTimeString(),
          simulationTime: data.simulation_time ?? data.signals[0]?.simulation_time ?? null,
          phaseId: data.phase_id ?? data.signals[0]?.phase_id ?? null,
          fromPhase: prevPhase,
          toPhase: nextPhase,
          decisionId: data.decision_id || data.signals[0]?.decision_id || '—',
          adaptiveAction: data.signals[0]?.adaptive_action || 'NOMINAL',
          remainingTime: data.remaining_time ?? data.signals[0]?.remaining_time ?? 0,
          signalMode: data.signal_mode || 'paired_corridor',
        };

        sharedHistory = [entry, ...sharedHistory].slice(0, 40);
        historySubscribers.forEach((cb) => cb([...sharedHistory]));
      }
    }
  });
}

function summarizePhaseFromSig(sigStr) {
  const parts = sigStr.split('|').map((p) => p.split(':'));
  const greens = parts.filter(([, st]) => st === 'GREEN').map(([d]) => d);
  const yellows = parts.filter(([, st]) => st === 'YELLOW').map(([d]) => d);
  if (yellows.length > 0) return `${yellows.join('+')} YELLOW`;
  if (greens.length > 0) return `${greens.join('+')} GREEN`;
  return 'ALL RED';
}

startHistoryListener();

export function useSignalHistory() {
  const [history, setHistory] = useState(() => [...sharedHistory]);
  const mounted = useRef(true);

  useEffect(() => {
    mounted.current = true;
    const handler = (next) => {
      if (mounted.current) setHistory(next);
    };
    historySubscribers.add(handler);
    setHistory([...sharedHistory]);
    return () => {
      mounted.current = false;
      historySubscribers.delete(handler);
    };
  }, []);

  return history;
}
