import { useEffect } from 'react';
import { wsHeartbeat } from '../api/websocket';
import { useConnectionStore } from '../store/connectionStore';
import { useHardwareStatus } from '../api/queries/useHardwareStatus';

export function useHeartbeatWebSocket() {
  const updateHealth = useConnectionStore((state) => state.updateHealthFromHeartbeat);
  const setFastApiStatus = useConnectionStore((state) => state.setFastApiStatus);
  const updateHardwareHealth = useConnectionStore((state) => state.updateHardwareHealth);
  const { data: hardwareData } = useHardwareStatus();

  useEffect(() => {
    const unsubStatus = wsHeartbeat.subscribeStatus((status) => {
      if (status === 'RECONNECTING' || status === 'DISCONNECTED') {
        setFastApiStatus(status);
      }
    });

    const unsubscribe = wsHeartbeat.subscribe((data) => {
      if (data.event === 'heartbeat') {
        updateHealth(data);
      }
    });

    return () => {
      unsubscribe();
      unsubStatus();
    };
  }, [updateHealth, setFastApiStatus]);

  useEffect(() => {
    if (hardwareData) {
      updateHardwareHealth(hardwareData);
    }
  }, [hardwareData, updateHardwareHealth]);
}
