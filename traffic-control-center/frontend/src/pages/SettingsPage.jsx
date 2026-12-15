import React, { useState, useEffect } from 'react';
import { Volume2, VolumeX, BookOpen, Server, Radio } from 'lucide-react';
import { useSystemHealth } from '../api/queries/useSystemHealth';
import { useSystemStatus } from '../api/queries/useSystemStatus';
import { wsSignals, wsLogs, wsHeartbeat, wsManager } from '../api/websocket';
import { useUIStore } from '../store/uiStore';
import { SectionCard } from '../components/layout/SectionCard';
import { StatusBadge } from '../components/layout/StatusBadge';
import { soundEffects } from '../theme/soundEffects';

export function SettingsPage() {
  const { data: systemHealth } = useSystemHealth();
  const { data: rootStatus } = useSystemStatus();
  const setGuideOpen = useUIStore((s) => s.setGuideOpen);

  const [isMuted, setIsMuted] = useState(soundEffects.isMuted());
  const [wsStates, setWsStates] = useState({
    signals: wsSignals.status,
    logs: wsLogs.status,
    heartbeat: wsHeartbeat.status,
    live: wsManager.status,
  });

  useEffect(() => {
    const u1 = wsSignals.subscribeStatus((s) => setWsStates((p) => ({ ...p, signals: s })));
    const u2 = wsLogs.subscribeStatus((s) => setWsStates((p) => ({ ...p, logs: s })));
    const u3 = wsHeartbeat.subscribeStatus((s) => setWsStates((p) => ({ ...p, heartbeat: s })));
    const u4 = wsManager.subscribeStatus((s) => setWsStates((p) => ({ ...p, live: s })));
    return () => {
      u1();
      u2();
      u3();
      u4();
    };
  }, []);

  const handleToggleAudio = () => {
    const next = soundEffects.toggleMute();
    setIsMuted(next);
    if (!next) soundEffects.playClick();
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Operator Preferences */}
        <SectionCard
          title="Control Center Preferences"
          subtitle="Audio cues and reference documentation"
          icon={Volume2}
        >
          <div className="space-y-3 text-sm">
            <div className="flex items-center justify-between p-3.5 rounded-lg bg-[#11161D] border border-[#273242]">
              <div>
                <div className="font-medium text-[#F3F4F6]">Audio Alerts & Click Cues</div>
                <div className="text-xs text-[#9CA3AF]">
                  Sound feedback for signal phase transitions and emergency overrides
                </div>
              </div>
              <button
                type="button"
                onClick={handleToggleAudio}
                className="px-3.5 py-2 rounded-lg bg-[#171E28] hover:bg-[#1E2734] border border-[#273242] text-[#F3F4F6] flex items-center gap-1.5"
              >
                {isMuted ? (
                  <>
                    <VolumeX className="w-4 h-4 text-[#6B7280]" />
                    <span>Muted</span>
                  </>
                ) : (
                  <>
                    <Volume2 className="w-4 h-4 text-[#60A5FA]" />
                    <span>Enabled</span>
                  </>
                )}
              </button>
            </div>

            <div className="flex items-center justify-between p-3.5 rounded-lg bg-[#11161D] border border-[#273242]">
              <div>
                <div className="font-medium text-[#F3F4F6]">Master Operations Guide</div>
                <div className="text-xs text-[#9CA3AF]">
                  Architecture reference for the 5-agent pipeline, GLIDE, and MQTT topics
                </div>
              </div>
              <button
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setGuideOpen(true);
                }}
                className="px-3.5 py-2 rounded-lg bg-[#3B82F6] hover:bg-[#2563EB] text-white font-medium flex items-center gap-1.5"
              >
                <BookOpen className="w-4 h-4" />
                <span>Open Guide</span>
              </button>
            </div>
          </div>
        </SectionCard>

        {/* Backend Subsystem Diagnostics */}
        <SectionCard
          title="Backend & Provider Diagnostics"
          subtitle="Live status from /api/v1/system/status"
          icon={Server}
        >
          <div className="space-y-2.5 text-sm">
            <div className="flex items-center justify-between p-3 rounded-lg bg-[#11161D] border border-[#273242]">
              <span className="text-[#9CA3AF]">Data Source Type</span>
              <span className="font-mono text-[#F3F4F6]">
                {rootStatus?.data_source_type || systemHealth?.source || '—'}
              </span>
            </div>
            <div className="flex items-center justify-between p-3 rounded-lg bg-[#11161D] border border-[#273242]">
              <span className="text-[#9CA3AF]">Confidence</span>
              <span className="font-mono text-[#F3F4F6]">
                {systemHealth?.confidence || rootStatus?.confidence || '—'}
              </span>
            </div>
            {systemHealth?.subsystems &&
              Object.entries(systemHealth.subsystems).map(([key, val]) => (
                <div
                  key={key}
                  className="flex items-center justify-between p-3 rounded-lg bg-[#11161D] border border-[#273242]"
                >
                  <span className="text-[#9CA3AF] font-mono">{key}</span>
                  <StatusBadge
                    variant={val === 'HEALTHY' || val === 'ONLINE' ? 'success' : 'neutral'}
                    dot
                  >
                    {val}
                  </StatusBadge>
                </div>
              ))}
          </div>
        </SectionCard>
      </div>

      {/* WebSocket Diagnostics */}
      <SectionCard
        title="WebSocket Channel Diagnostics"
        subtitle="Real-time socket states managed by WebSocketManager"
        icon={Radio}
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-sm">
          {[
            { name: '/ws/signals', status: wsStates.signals },
            { name: '/ws/logs', status: wsStates.logs },
            { name: '/ws/heartbeat', status: wsStates.heartbeat },
            { name: '/ws/live', status: wsStates.live },
          ].map((ch) => (
            <div
              key={ch.name}
              className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 flex items-center justify-between"
            >
              <span className="font-mono text-[#F3F4F6]">{ch.name}</span>
              <StatusBadge
                variant={
                  ch.status === 'CONNECTED'
                    ? 'success'
                    : ch.status === 'DISCONNECTED'
                    ? 'neutral'
                    : 'warning'
                }
                dot
              >
                {ch.status}
              </StatusBadge>
            </div>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
