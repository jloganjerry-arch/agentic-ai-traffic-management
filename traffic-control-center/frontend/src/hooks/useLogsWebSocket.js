import { useState, useEffect } from 'react';
import { wsLogs } from '../api/websocket';

let sharedLogs = [];
const logSubscribers = new Set();
let wsLogStarted = false;

function ensureLogListener() {
  if (wsLogStarted) return;
  wsLogStarted = true;

  wsLogs.subscribe((data) => {
    if (
      data.event === 'pipeline_event' ||
      data.event === 'log_event' ||
      data.event === 'scenario_injected'
    ) {
      const entry = {
        timestamp: data.timestamp
          ? (data.timestamp.includes('T') ? new Date(data.timestamp).toLocaleTimeString() : data.timestamp)
          : new Date().toLocaleTimeString(),
        level: data.level || 'INFO',
        source: data.source || (data.event === 'scenario_injected' ? 'ScenarioInjector' : 'Pipeline'),
        message: data.message || JSON.stringify(data),
      };
      sharedLogs = [entry, ...sharedLogs].slice(0, 100);
      logSubscribers.forEach((cb) => cb([...sharedLogs]));
    }
  });
}

ensureLogListener();

export function useLogsWebSocket(initialLogs = []) {
  const [logs, setLogs] = useState(() => (sharedLogs.length > 0 ? [...sharedLogs] : initialLogs));

  useEffect(() => {
    if (Array.isArray(initialLogs) && initialLogs.length > 0 && sharedLogs.length === 0) {
      sharedLogs = [...initialLogs].slice(0, 100);
      setLogs([...sharedLogs]);
    }
  }, [initialLogs]);

  useEffect(() => {
    const handler = (next) => setLogs(next);
    logSubscribers.add(handler);
    if (sharedLogs.length > 0) {
      setLogs([...sharedLogs]);
    }
    return () => {
      logSubscribers.delete(handler);
    };
  }, []);

  return logs;
}
