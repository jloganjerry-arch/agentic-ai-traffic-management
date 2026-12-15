import React, { useState, useRef, useEffect } from 'react';
import {
  Menu,
  Bell,
  BookOpen,
  Radio,
  Server,
  AlertTriangle,
} from 'lucide-react';
import { useUIStore, WORKSPACE_META } from '../../store/uiStore';
import { useConnectionStore } from '../../store/connectionStore';
import { useTrafficOverview } from '../../api/queries/useTrafficOverview';
import { useLiveClock } from '../../hooks/useLiveClock';
import { useLogsWebSocket } from '../../hooks/useLogsWebSocket';
import { StatusBadge } from './StatusBadge';
import { soundEffects } from '../../theme/soundEffects';

export function TopBar() {
  const { activeWorkspace, toggleMobileDrawer, setGuideOpen } = useUIStore();
  const { fastApiStatus, sumoStatus, latencyMs } = useConnectionStore();
  const { data: overview } = useTrafficOverview();
  const logs = useLogsWebSocket([]);
  const clock = useLiveClock();

  const [notifOpen, setNotifOpen] = useState(false);
  const notifRef = useRef(null);

  useEffect(() => {
    const handleOutside = (e) => {
      if (notifRef.current && !notifRef.current.contains(e.target)) {
        setNotifOpen(false);
      }
    };
    if (notifOpen) document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, [notifOpen]);

  const pageMeta = WORKSPACE_META[activeWorkspace] || WORKSPACE_META.overview;
  const activeScenario = overview?.active_scenario || 'normal';
  const currentPhase = overview?.current_signal_phase || '—';
  const isEmergency = overview?.ai_control_mode === 'EMERGENCY_GREEN_CORRIDOR' || (overview?.emergency_vehicle_count ?? 0) > 0;

  // Real notifications derived from live WebSocket logs and system states
  const alertLogs = logs.filter(
    (l) => l.level === 'WARN' || l.level === 'ERROR' || l.source === 'ScenarioInjector'
  ).slice(0, 8);
  const recentEvents = alertLogs.length > 0 ? alertLogs : logs.slice(0, 5);

  return (
    <header className="h-16 border-b border-[#273242] bg-[#11161D] px-4 md:px-6 flex items-center justify-between gap-4 shrink-0 z-30 select-none">
      {/* Left: Mobile Drawer Button + Page Title */}
      <div className="flex items-center gap-3 min-w-0">
        <button
          type="button"
          onClick={() => {
            soundEffects.playClick();
            toggleMobileDrawer();
          }}
          className="lg:hidden p-2 rounded-lg bg-[#171E28] border border-[#273242] text-[#9CA3AF] hover:text-[#F3F4F6] transition-colors"
          aria-label="Open navigation"
        >
          <Menu className="w-4 h-4" />
        </button>

        <div className="min-w-0">
          <h1 className="text-lg font-semibold text-[#F3F4F6] tracking-tight truncate">
            {pageMeta.title}
          </h1>
          <p className="text-sm text-[#9CA3AF] hidden sm:block truncate">
            {pageMeta.subtitle}
          </p>
        </div>
      </div>

      {/* Right: Connection Status, Simulation Status, Notifications, Manual, Clock */}
      <div className="flex items-center gap-2.5 shrink-0">
        {/* System Connection Status */}
        <div className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-[#171E28] border border-[#273242] text-sm">
          <Server className="w-4 h-4 text-[#60A5FA]" />
          <span className="text-[#9CA3AF]">API</span>
          <StatusBadge
            variant={fastApiStatus === 'ONLINE' ? 'success' : 'warning'}
            dot
          >
            {fastApiStatus}
            {latencyMs !== null && fastApiStatus === 'ONLINE' ? ` (${latencyMs}ms)` : ''}
          </StatusBadge>
        </div>

        {/* Simulation Status */}
        <div className="hidden xl:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-[#171E28] border border-[#273242] text-sm">
          <Radio className="w-4 h-4 text-[#60A5FA]" />
          <span className="text-[#9CA3AF]">SUMO</span>
          <StatusBadge variant={sumoStatus === 'ONLINE' ? 'success' : 'neutral'} dot>
            {sumoStatus}
          </StatusBadge>
          <span className="text-[#273242]">|</span>
          <span className="font-mono text-sm text-[#F3F4F6]">{currentPhase}</span>
          {activeScenario !== 'normal' && (
            <StatusBadge variant={isEmergency ? 'danger' : 'warning'}>
              {activeScenario.replace('_', ' ').toUpperCase()}
            </StatusBadge>
          )}
        </div>

        {/* Notifications Area */}
        <div className="relative" ref={notifRef}>
          <button
            type="button"
            onClick={() => {
              soundEffects.playClick();
              setNotifOpen((prev) => !prev);
            }}
            className="relative p-2 rounded-lg bg-[#171E28] hover:bg-[#1E2734] border border-[#273242] text-[#9CA3AF] hover:text-[#F3F4F6] transition-colors"
            title="System Events & Notifications"
          >
            <Bell className="w-4 h-4" />
            {(isEmergency || alertLogs.length > 0) && (
              <span
                className={`absolute top-1.5 right-1.5 w-2 h-2 rounded-full ${
                  isEmergency ? 'bg-[#EF4444]' : 'bg-[#3B82F6]'
                }`}
              />
            )}
          </button>

          {notifOpen && (
            <div className="absolute right-0 mt-2 w-80 sm:w-96 rounded-xl bg-[#171E28] border border-[#273242] shadow-xl z-50 overflow-hidden">
              <div className="px-4 py-2.5 border-b border-[#273242] flex items-center justify-between">
                <span className="text-xs font-semibold text-[#F3F4F6]">
                  Live System Notifications
                </span>
                <span className="text-[11px] font-mono text-[#6B7280]">
                  /ws/logs stream
                </span>
              </div>

              {isEmergency && (
                <div className="px-4 py-2.5 bg-[#EF4444]/10 border-b border-[#EF4444]/25 flex items-center gap-2 text-xs text-[#FCA5A5]">
                  <AlertTriangle className="w-4 h-4 text-[#EF4444] shrink-0" />
                  <span>Emergency Green Corridor preemption active.</span>
                </div>
              )}

              <div className="max-h-72 overflow-y-auto divide-y divide-[#273242]">
                {recentEvents.length === 0 ? (
                  <div className="p-4 text-xs text-[#9CA3AF] text-center">
                    No live events received yet.
                  </div>
                ) : (
                  recentEvents.map((ev, i) => (
                    <div key={i} className="px-4 py-2.5 text-xs space-y-1">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-[11px] text-[#60A5FA] truncate">
                          {ev.source}
                        </span>
                        <span className="font-mono text-[10px] text-[#6B7280] shrink-0">
                          {ev.timestamp}
                        </span>
                      </div>
                      <p className="text-[#D1D5DB] leading-snug break-words">
                        {ev.message}
                      </p>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>

        {/* Operations Manual */}
        <button
          type="button"
          onClick={() => {
            soundEffects.playClick();
            setGuideOpen(true);
          }}
          className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#171E28] hover:bg-[#1E2734] border border-[#273242] text-sm font-medium text-[#F3F4F6] transition-colors"
        >
          <BookOpen className="w-4 h-4 text-[#60A5FA]" />
          <span>Guide</span>
        </button>

        {/* Live Clock */}
        <div className="hidden sm:block font-mono text-sm text-[#9CA3AF] bg-[#171E28] border border-[#273242] px-3 py-1.5 rounded-lg">
          {clock}
        </div>
      </div>
    </header>
  );
}
